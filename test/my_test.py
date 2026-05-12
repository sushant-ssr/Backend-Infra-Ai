from app.calculation import add, subtract, multiply, divide, Bankacc, Insufficient_funds
import pytest

@pytest.mark.parametrize("num1, num2, expected", [
    (4,7,11), (1,2,3), (10,34,44)
])
def test_add(num1, num2, expected):
    print("testing add function")
    assert add(num1, num2)==expected

def test_subtract():
    assert subtract(9,5)==4

def test_mutiply():
    assert multiply(5,9)==45

def test_divide():
    assert divide(49,7)==7



@pytest.fixture
def zero_bank_acc():
    return Bankacc()

@pytest.fixture
def bank_acc():
    return Bankacc(50)

def test_bank_initial_amt(bank_acc):
    assert bank_acc.balance==50

def test_bank_default(zero_bank_acc):
    assert zero_bank_acc.balance==0

def test_withdraw(bank_acc):
    bankacc=bank_acc
    bankacc.withdraw(20)
    assert bankacc.balance==30

def test_deposit(bank_acc):
    bankacc=bank_acc
    bankacc.deposit(20)
    assert bankacc.balance==70

def test_interest(bank_acc):
    bankacc=bank_acc
    bankacc.collect_interest()
    assert int(bankacc.balance)==55

@pytest.mark.parametrize("deposited, withdrew, expected", [
    (200,100,100), (120,20,100), (100,30,70)
])
def test_bank_transaction(zero_bank_acc, deposited, withdrew, expected):
    zero_bank_acc.deposit(deposited)
    zero_bank_acc.withdraw(withdrew)
    assert zero_bank_acc.balance==expected

def insuffient_funds(bank_acc):
    with pytest.raises(Insufficient_funds):
        bank_acc.withdraw(200)


