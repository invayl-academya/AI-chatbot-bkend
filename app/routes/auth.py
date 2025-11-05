from datetime import timezone, timedelta , datetime
from typing import Optional, Annotated

from dns.dnssecalgs import algorithms
from fastapi import APIRouter , status  , HTTPException , Response , Depends
from fastapi.security import OAuth2PasswordBearer

from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import  Session
from passlib.context import CryptContext
import jwt
from ..database import get_db
from ..models import Users
from ..config import settings

authRouter = APIRouter(prefix="/auth" , tags=["auth"])

bcrypt_context = CryptContext(
    schemes=["bcrypt_sha256"] ,
    deprecated = "auto"
)

JWT_SECRET = settings.jwt_secret
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTE = settings.access_token_expire_minutes





def hash_password(password :str ) -> str :
    return  bcrypt_context.hash(password)



def verify_password(plain :str , hashed : str ) -> bool :
    return  bcrypt_context.verify(plain , hashed)

class UserRequest(BaseModel):
    name :str
    email :EmailStr    # john@gmail.com
    role : str = "user"
    username :str = Field(... , min_length= 3 , max_length=20)
    password : str = Field(... , min_length=6 , max_length=30)

class LoginRequest(BaseModel) :
    email : EmailStr
    password :str



#this model  fetch /creating user
class UserOut(BaseModel):
    id :int
    name: Optional[str]
    email: EmailStr  # john@gmail.com
    role: str
    username: Optional[str]
    is_active : bool
    class Config:
        form_attributes = True #pydentic v2


class TokenResponse(BaseModel):
    access_token :str
    token_type : str = "bearer"
    id : int
    name :Optional[str]
    username : Optional[str]
    role :str



oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/login")

db_link = Annotated[Session , Depends(get_db)]

@authRouter.post("/register" , response_model = UserOut ,  status_code = status.HTTP_201_CREATED)
async def register_user(payload : UserRequest , db : db_link) :
    email  = payload.email.strip().lower()
    username = payload.username.strip()

    existing = (
        db.query(Users)
        .filter((Users.email == email) | (Users.username == username)).first()
    )
    if existing :
        if existing.email == email :
            raise HTTPException(status_code=409 , detail="email already Exist ")
        if existing.username == username:
            raise HTTPException(status_code=409, detail="username already Exist ")

        raise   HTTPException(status_code=409, detail="user already Exist ")

    user = Users(
        name = payload.name,
        email = email,
        username = username,
        role = payload.role,
        hashed_password = hash_password(payload.password),
        is_active = True
    )

    db.add(user)
    db.commit()
    db.refresh(user)
    return  user



@authRouter.get("/users" , response_model=list[UserOut])
async def get_users(db: db_link) :
    return  db.query(Users).all()


def create_access_token (email :EmailStr , user_id :int , expires_delta :Optional[timedelta] =None) :
    to_encode = {"sub" : email , "uid" : user_id  }
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTE))
    to_encode.update({ "exp" : expire})
    return  jwt.encode(to_encode , JWT_SECRET , algorithm = ALGORITHM)

@authRouter.post("/login"  , response_model=TokenResponse ,  status_code = status.HTTP_201_CREATED )
async def login(payload : LoginRequest , db:db_link , response : Response) :
    user = db.query(Users).filter(Users.email == payload.email.lower().strip()).first()
    if not user or not verify_password(payload.password , user.hashed_password):
        raise HTTPException(status_code=401 , detail= "invalid credential")
    # return  user
    token = create_access_token(email=user.email , user_id= user.id)
    response.set_cookie(
        key="access_token" ,
        value = token ,
        httponly=True ,
        max_age=60 * 60 , # 1 hour
        samesite="lax" ,
        secure=False

    )

    # return  {"msg" "login route"}
    return  TokenResponse(
        access_token=token ,
        id = user.id ,
        name = user.name ,
        email = user.email ,
        username = user.username ,
        role = user.role
    )



def get_current_user(token :Annotated[str , Depends(oauth2_bearer)] , db:db_link):
    try :
        payload = jwt.decode(token , JWT_SECRET , algorithms=[ALGORITHM])

        email :str = payload.get("sub")

        user_id :int = payload.get("uid")

        if email is None or user_id is None :
            raise HTTPException(status_code=401 , detail="invalid Token")

    except jwt.ExpiredSignatureError :
        raise  HTTPException(status_code=401 , detail= "Token expired")

    except jwt.InvalidTokenError :
        raise  HTTPException(status_code=401 , detail= "invalid expired")

    user = db.query(Users).filter(Users.id == user_id).first()

    return  user


@authRouter.get("/profile" , response_model=UserOut , status_code=status.HTTP_201_CREATED)
async def get_me(current_user : Annotated[Users , Depends(get_current_user)]):
    return  current_user




    # return  {"message" :"register route"}