"""
验证码模型（用于二次鉴权）
"""
from sqlalchemy import Column, BigInteger, String, Enum, DateTime, Boolean, Integer
from sqlalchemy.sql import func
from app.core.database import Base


class VerificationCode(Base):
    """验证码模型"""
    __tablename__ = "verification_codes"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, comment="用户ID")
    code = Column(String(10), nullable=False, comment="验证码")
    action = Column(Enum("reset_password", "delete_data", "change_role", "export_data", "login_verify"), 
                   nullable=False, comment="操作类型：重置密码/删除数据/修改角色/导出数据/登录验证")
    email = Column(String(100), comment="邮箱（发送到的邮箱）")
    phone = Column(String(20), comment="手机号")
    is_used = Column(Boolean, default=False, nullable=False, comment="是否已使用")
    is_expired = Column(Boolean, default=False, nullable=False, comment="是否已过期")
    expires_at = Column(DateTime, nullable=False, comment="过期时间")
    used_at = Column(DateTime, comment="使用时间")
    ip_address = Column(String(50), comment="请求IP地址")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    # 有效期（分钟）
    EXPIRE_MINUTES = 10