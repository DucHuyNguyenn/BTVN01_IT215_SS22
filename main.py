from bcrypt import gensalt
import bcrypt
import jwt
from fastapi import FastAPI, Depends, status, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.database import db_live, Session, Base, engine
from app.schemas import RegisterForm, LoginForm
from app.model import UserInfo
from datetime import datetime, timedelta, timezone

app = FastAPI()

Base.metadata.create_all(bind=engine)
now = datetime.now(timezone.utc)

ALGORITHMS = "HS256"
SECRETKEY = "sdofjasojdsdakfhgshdgfjhas"

# HTTPBearer sẽ tự động đọc header: Authorization: Bearer <token>
bearer_scheme = HTTPBearer()

def hashsed(password: str) -> str:
    pass_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(pass_bytes, salt).decode("utf-8")

def check_password(password: bytes, hashesdpw: bytes) -> bool:
    return bcrypt.checkpw(password, hashesdpw)

def give_jwt(data: dict):
    return jwt.encode(data, SECRETKEY, algorithm=ALGORITHMS)

@app.post("/api/register", tags=["User"], status_code=status.HTTP_201_CREATED)
def user_register(user: RegisterForm, db: Session = Depends(db_live)):
    new_user = UserInfo(**user.model_dump())
    new_user.password = hashsed(user.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "status": status.HTTP_201_CREATED,
        "message": "CREATE DONE"
    }


@app.post("/api/login", tags=["User"], status_code=status.HTTP_200_OK)
def user_login(login: LoginForm, db: Session = Depends(db_live)):
    user = db.query(UserInfo).filter(login.username == UserInfo.username).first()
    if not user:
        return {
            "status": status.HTTP_401_UNAUTHORIZED,
            "message": "User is not available"
        }
    if check_password(login.password.encode("utf-8"), user.password.encode("utf-8")):
        data = {
            "sub": user.username,
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=30)).timestamp())
        }
        code = give_jwt(data)
        return {
            "status": status.HTTP_200_OK,
            "message": "account correct",
            "code": code
        }
    else:
        return {
            "status": status.HTTP_401_UNAUTHORIZED,
            "message": "Invalid username or password"
        }


@app.get("/api/profile", tags=["User"], status_code=status.HTTP_200_OK)
def get_profile(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    """
    Kiểm tra JWT token từ header Authorization: Bearer <token>.
    - Giải mã và xác thực chữ ký bằng SECRET_KEY.
    - Kiểm tra thời hạn token (exp).
    - Nếu hợp lệ: trả về lời chào "Welcome, <username>!".
    - Nếu không hợp lệ hoặc hết hạn: trả về 401 Unauthorized.
    """
    token = credentials.credentials  # Lấy phần <token> từ "Bearer <token>"

    try:
        # Giải mã token: tự động xác thực chữ ký (SECRETKEY) và thời hạn (exp)
        payload = jwt.decode(token, SECRETKEY, algorithms=[ALGORITHMS])
        username: str = payload.get("sub")

        if not username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token không hợp lệ: thiếu thông tin người dùng.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return {"message": f"Welcome, {username}!"}

    except jwt.ExpiredSignatureError:
        # Token đã hết hạn (exp đã qua)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token đã hết hạn.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        # Chữ ký sai hoặc token bị giả mạo / sai định dạng
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token không hợp lệ.",
            headers={"WWW-Authenticate": "Bearer"},
        )

