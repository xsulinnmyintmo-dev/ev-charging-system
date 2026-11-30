import uuid
from decimal import Decimal
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from jose import jwt, JWTError

from app.core.config import settings
from app.database.connection import get_db
from app.models.user import User, Role
from app.models.customer import Customer
from app.schemas.user import (
    Token,
    UserCreate,
    UserResponse,
    LoginRequest,
    RefreshTokenRequest,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    RoleResponse,
)
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
)
from app.core.deps import get_current_user, RoleChecker

router = APIRouter(prefix="/auth", tags=["Authentication & User Management"])

@router.post("/register", response_model=UserResponse)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    # Check if user already exists
    existing_user = await db.execute(select(User).where(User.email == user_in.email))
    if existing_user.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email is already registered")

    # Resolve Role
    role_res = await db.execute(select(Role).where(Role.name == user_in.role_name.upper()))
    role = role_res.scalar_one_or_none()
    if not role:
        role = Role(name=user_in.role_name.upper(), description=f"Role for {user_in.role_name}")
        db.add(role)
        await db.flush()

    new_user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        phone=user_in.phone,
        is_active=user_in.is_active,
        role_id=role.id,
    )
    db.add(new_user)
    await db.flush()

    # Automatically create customer profile if CUSTOMER role
    if role.name.upper() == "CUSTOMER":
        customer = Customer(
            user_id=new_user.id,
            customer_code=f"CUST-{uuid.uuid4().hex[:6].upper()}",
            account_balance=Decimal("0.00"),
        )
        db.add(customer)

    await db.commit()
    
    # Reload with role relationship
    stmt = select(User).where(User.id == new_user.id).options(selectinload(User.role))
    res = await db.execute(stmt)
    return res.scalar_one()

@router.post("/token", response_model=Token)
async def login_oauth2(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.email == form_data.username).options(selectinload(User.role))
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
        token_type="bearer",
    )

@router.post("/login", response_model=Token)
async def login_json(login_data: LoginRequest, db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.email == login_data.email).options(selectinload(User.role))
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    return Token(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
        token_type="bearer",
    )

@router.post("/refresh-token", response_model=Token)
async def refresh_access_token(req: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(req.refresh_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id_str: str = payload.get("sub")
        token_type: str = payload.get("type")
        if user_id_str is None or token_type != "refresh":
            raise credentials_exception
        user_id = uuid.UUID(user_id_str)
    except (JWTError, ValueError):
        raise credentials_exception

    stmt = select(User).where(User.id == user_id).options(selectinload(User.role))
    res = await db.execute(stmt)
    user = res.scalar_one_or_none()
    if not user or not user.is_active:
        raise credentials_exception

    return Token(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
        token_type="bearer",
    )

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/profile", response_model=UserResponse)
async def update_profile(
    profile_in: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if profile_in.full_name is not None:
        current_user.full_name = profile_in.full_name
    if profile_in.phone is not None:
        current_user.phone = profile_in.phone
    
    await db.commit()
    await db.refresh(current_user)
    return current_user

@router.post("/change-password")
async def change_password(
    pwd_in: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not verify_password(pwd_in.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password incorrect")

    current_user.hashed_password = get_password_hash(pwd_in.new_password)
    await db.commit()
    return {"message": "Password updated successfully"}

# Admin User Management
@router.get("/users", response_model=List[UserResponse], dependencies=[Depends(RoleChecker(["ADMIN"]))])
async def list_all_users(db: AsyncSession = Depends(get_db)):
    stmt = select(User).options(selectinload(User.role))
    res = await db.execute(stmt)
    return res.scalars().all()

@router.get("/roles", response_model=List[RoleResponse], dependencies=[Depends(RoleChecker(["ADMIN"]))])
async def list_roles(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Role))
    return res.scalars().all()
