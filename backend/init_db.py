"""
初始化数据库：创建表结构 + 添加测试用户
用法: python init_db.py
"""
from app.core.database import engine, SessionLocal
from app.models.base import Base
from app.core.security import get_password_hash
from app.models.user import User, UserRole, PoliticalStatus


def init():
    # 1. 创建所有表
    print("Creating all tables...")
    Base.metadata.create_all(bind=engine)
    print("  Tables created ✅")

    # 2. 检查是否已有测试用户
    db = SessionLocal()
    existing = db.query(User).filter(User.student_id == "2024001").first()
    if existing:
        print("  Test user already exists ✅")
    else:
        user = User(
            student_id="2024001",
            name="测试团支书",
            phone="13800138000",
            email="test@example.com",
            class_name="计算机2101班",
            department="计算机科学与技术学院",
            role=UserRole.SECRETARY,
            political_status=PoliticalStatus.LEAGUE_MEMBER,
            hashed_password=get_password_hash("123456"),
        )
        db.add(user)

        # 添加一个测试团员
        user2 = User(
            student_id="2024002",
            name="测试团员",
            phone="13800138001",
            email="member@example.com",
            class_name="计算机2101班",
            department="计算机科学与技术学院",
            role=UserRole.MEMBER,
            political_status=PoliticalStatus.LEAGUE_MEMBER,
            hashed_password=get_password_hash("123456"),
        )
        db.add(user2)

        # 添加一个管理员
        admin = User(
            student_id="admin",
            name="团委管理员",
            phone="13800138002",
            email="admin@example.com",
            department="校团委",
            role=UserRole.ADMIN,
            political_status=PoliticalStatus.PARTY_MEMBER,
            hashed_password=get_password_hash("admin123"),
        )
        db.add(admin)

        db.commit()
        print("  Test users created ✅")

    # 3. 同步布局模板
    try:
        from app.services.layout_template_service import sync_layout_templates
        count = sync_layout_templates(db)
        print(f"  Synced {count} layout templates ✅")
    except Exception as e:
        print(f"  Template sync failed (non-fatal): {e}")

    db.close()


if __name__ == "__main__":
    init()
    print("\nDone! Test accounts:")
    print("  学号: 2024001  密码: 123456  (团支书)")
    print("  学号: 2024002  密码: 123456  (普通团员)")
    print("  学号: admin    密码: admin123 (管理员)")
