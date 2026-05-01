# done using sqlalchemy
from fastapi import FastAPI, status, HTTPException, Depends, APIRouter
from .. import schema, database, model, oauth2
from sqlalchemy.orm import Session

router=APIRouter(
    prefix="/vote",
    tags=["Vote"]
)

@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(vote: schema.Vote, db: Session= Depends(database.get_db), current_user: model.User = Depends(oauth2.get_current_user)):
    task=db.query(model.Task).filter(model.Task.id== vote.task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Task with id: {vote.task_id} does not exist")

    vote_query = db.query(model.Votes).filter(model.Votes.task_id==vote.task_id, model.Votes.user_id==current_user.id)
    # SELECT * FROM votes WHERE task_id = [the_task_id_you_passed]  AND user_id = [the_id_from_your_token];
    found_vote= vote_query.first()

    if (vote.dir==1): # it is like pressing 'like' to like
        if found_vote: # this snippets check that you have already liked or not
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"user {current_user.id} has already voted in task {vote.task_id}")
        # but if not already liked
        new_vote= model.Votes(task_id= vote.task_id, user_id=current_user.id)
        db.add(new_vote)
        db.commit()
        return {"message": "Successfully added vote"}
        
    else: # it is like delete preexsiting vote that is done mistakenly i.e vote.dir=0
        if not found_vote:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Vote doesn't exist")
        # if found_vote
        vote_query.delete(synchronize_session=False)
        db.commit()
        return {"message": "Successfully deleted vote"}

