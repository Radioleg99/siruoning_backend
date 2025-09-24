from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from datetime import datetime, timedelta
from typing import Optional
import httpx
import json

router = APIRouter()

@router.post("/wx-login")
async def wx_login(
    *,
    request: Request,
    db: Session = Depends(get_db),
):
    """微信小程序登录"""
    try:
        # 获取请求数据
        data = await request.json()
        code = data.get("code")
        
        if not code:
            raise HTTPException(
                status_code=400,
                detail="缺少微信授权码"
            )
        
        # 调用微信API获取openid
        wx_response = await get_wx_openid(code)
        
        if "errcode" in wx_response:
            raise HTTPException(
                status_code=400,
                detail=f"微信API错误: {wx_response.get('errmsg', '未知错误')}"
            )
        
        openid = wx_response.get("openid")
        session_key = wx_response.get("session_key")
        
        # 查找或创建用户
        user = db.query(User).filter(User.openid == openid).first()
        
        if not user:
            # 创建新用户
            user = User(
                openid=openid,
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        
        # 生成JWT token（简化版）
        token = generate_token(user.id)
        
        return {
            "message": "登录成功",
            "token": token,
            "user_id": user.id,
            "openid": user.openid,
            "is_new_user": user.nickname is None
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"登录失败: {str(e)}"
        )

@router.post("/wx-update-userinfo")
async def wx_update_userinfo(
    *,
    request: Request,
    db: Session = Depends(get_db),
):
    """更新微信用户信息"""
    try:
        data = await request.json()
        openid = data.get("openid")
        user_info = data.get("userInfo", {})
        
        if not openid:
            raise HTTPException(
                status_code=400,
                detail="缺少openid"
            )
        
        user = db.query(User).filter(User.openid == openid).first()
        if not user:
            raise HTTPException(
                status_code=404,
                detail="用户不存在"
            )
        
        # 更新用户信息
        user.nickname = user_info.get("nickName")
        user.avatar_url = user_info.get("avatarUrl")
        
        db.commit()
        db.refresh(user)
        
        return {
            "message": "用户信息更新成功",
            "user": user
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"更新失败: {str(e)}"
        )

@router.get("/me")
def get_current_user_info(
    openid: str,
    db: Session = Depends(get_db),
):
    """获取当前用户信息"""
    user = db.query(User).filter(User.openid == openid).first()
    if not user:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )
    return user

# 辅助函数
async def get_wx_openid(code: str):
    """调用微信API获取openid"""
    # 这里需要配置您的微信小程序AppID和AppSecret
    appid = "your_appid_here"
    secret = "your_secret_here"
    
    url = f"https://api.weixin.qq.com/sns/jscode2session?appid={appid}&secret={secret}&js_code={code}&grant_type=authorization_code"
    
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.json()

def generate_token(user_id: int):
    """生成JWT token（简化版）"""
    # 这里应该使用JWT库生成token
    # 为了简化，返回一个模拟token
    return f"token_{user_id}_{int(datetime.now().timestamp())}" 