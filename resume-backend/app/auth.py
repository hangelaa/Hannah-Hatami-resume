from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext

# -------------------
# jwt
#--------------------
SECRET_KEY = "supersecretkey123"       
ALGORITHM = "HS256"                   
ACCESS_TOKEN_EXPIRE_MINUTES = 60       

# -------------------
# hash
# -------------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    هش کردن پسورد به روش bcrypt
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    بررسی می‌کند که پسورد وارد شده با هش ذخیره شده مطابقت دارد یا نه
    """
    return pwd_context.verify(plain_password, hashed_password)


# -------------------
def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    """
    ایجاد یک JWT با اطلاعات کاربر و زمان انقضا
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# -------------------
def verify_token(token: str) -> dict | None:
    """
    بررسی JWT دریافتی؛ در صورت معتبر بودن payload بازگردانده می‌شود
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


# -------------------
if __name__ == "__main__":
    password = "admin123"
    hashed = hash_password(password)
    print("پسورد هش شده:", hashed)
    print("بررسی پسورد درست:", verify_password("admin123", hashed))
    print("بررسی پسورد غلط:", verify_password("wrongpass", hashed))

