"""生成测试用户密码哈希的辅助脚本"""
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

if __name__ == "__main__":
    password = "test123456"
    hashed = pwd_context.hash(password)
    print(f"Password: {password}")
    print(f"Hash: {hashed}")
