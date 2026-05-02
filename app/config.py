from pydantic_settings import BaseSettings, SettingsConfigDict

class Setting(BaseSettings):
    database_hostname : str 
    database_port : str  # this is str because all these goes as url so str is better here
    database_password : str
    database_name : str
    database_username : str
    secret_key : str
    algorithm : str
    access_token_expire_minutes : int

    # now we have to tell the pydantic to import the required value from the .env file
    # Modern Pydantic V2 configuration
    model_config = SettingsConfigDict(env_file=".env")

# Create the instance
try:
    settings = Setting() # type: ignore
except Exception:
    # If the first one fails, try looking in the parent directory
    class SettingParent(Setting):
        model_config = SettingsConfigDict(env_file="../.env")
    settings = SettingParent() # type: ignore
# Pylance is complaining because it sees a class with 8 required fields, and you are calling Setting() with empty parentheses. It doesn't realize yet that these will be filled automatically by your .env file.