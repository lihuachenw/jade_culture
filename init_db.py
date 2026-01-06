# init_db.py
import os
from app import create_app, db
from app.models.user import User
from app.models.article import Article
from app.models.jade import Jade
from app.models.collection import Collection
from app.models.question import Question
from app.models.answer_record import AnswerRecord
from app.models.identify_question import IdentifyQuestion


def init_db():
    # 创建应用实例（假设create_app函数在app/__init__.py中定义）
    app = create_app(os.getenv('FLASK_CONFIG', 'default'))

    # 激活应用上下文
    with app.app_context():
        # 删除所有现有表（谨慎使用，生产环境不要执行）
        db.drop_all()
        # 创建所有表
        db.create_all()
        print("数据库表结构创建成功")

        # 添加初始数据
        # 1. 创建管理员用户
        admin = User(
            username='admin',
            email='admin@example.com',
            role='admin'
        )
        admin.set_password('admin123')  # 使用模型中定义的密码加密方法
        db.session.add(admin)

        # 2. 创建普通用户
        test_user = User(
            username='testuser',
            email='user@example.com',
            bio='A jade enthusiast'
        )
        test_user.set_password('user123')
        db.session.add(test_user)

        # 3. 创建示例文章
        intro_article = Article(
            title='玉石基础知识入门',
            category='jade_basics',
            content='玉石是一种珍贵的矿石，分为软玉和硬玉...',
            cover_url='/static/images/jade_basics_cover.jpg'
        )
        history_article = Article(
            title='中国玉石文化历史',
            category='culture_history',
            content='中国玉石文化源远流长，可追溯至新石器时代...',
            cover_url='/static/images/culture_cover.jpg'
        )
        db.session.add(intro_article)
        db.session.add(history_article)

        # 4. 创建示例玉石
        hetian_jade = Jade(
            name='和田白玉',
            type='Nephrite',
            origin='Xinjiang',
            era='Modern',
            description='质地温润，色泽洁白，是软玉中的珍品',
            image_url='/static/images/hetian_white.jpg',
            tags='nephrite,xinjiang,white'
        )
        burmese_jadeite = Jade(
            name='缅甸翡翠',
            type='Jadeite',
            origin='Myanmar',
            era='Modern',
            description='颜色浓郁，透明度高，质地细腻',
            image_url='/static/images/burmese_jadeite.jpg',
            tags='jadeite,myanmar,green'
        )
        db.session.add(hetian_jade)
        db.session.add(burmese_jadeite)

        # 5. 创建示例问题
        basic_question = Question(
            content='以下哪种属于软玉？',
            option_a='翡翠',
            option_b='和田玉',
            option_c='岫玉',
            option_d='独山玉',
            correct_answer='B',
            difficulty='basic',
            category='jade_basics',
            analysis='和田玉属于软玉，翡翠属于硬玉'
        )
        db.session.add(basic_question)

        # 6. 创建示例鉴别题目
        identify_q = IdentifyQuestion(
            image_url='/static/images/identify_test.jpg',
            is_real=True,
            reason='该玉石具有天然纹理和温润光泽，符合真品特征',
            knowledge_link=f'/articles/{intro_article.id}'
        )
        db.session.add(identify_q)

        # 提交所有数据
        db.session.commit()
        print("初始数据添加成功")
        print(f"管理员账号: admin@example.com 密码: admin123")
        print(f"测试用户账号: user@example.com 密码: user123")


if __name__ == '__main__':
    init_db()