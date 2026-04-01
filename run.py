from app import create_app

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        from app import db
        db.create_all()  # 自动创建数据库表
        print("✅ Tables created!")
    app.run(debug=True)