from fastapi import Header, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models import User


async def get_current_user(
    x_user_id: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Missing X-User-Id header")
    result = await db.execute(select(User).where(User.id == x_user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


async def require_parent(user: User = Depends(get_current_user)) -> User:
    if user.role != "parent":
        raise HTTPException(status_code=403, detail="Parent role required")
    return user


async def verify_student_access(student_id: str, user: User, db: AsyncSession) -> User:
    result = await db.execute(select(User).where(User.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if user.role == "student" and user.id != student.id:
        raise HTTPException(status_code=403, detail="Students can only access their own data")
    if user.role == "parent" and student.guardian_id != user.id and student.id != user.id:
        raise HTTPException(status_code=403, detail="Parent not authorized for this student")
    return student
