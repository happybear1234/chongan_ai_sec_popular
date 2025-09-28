# 閲嶅畨缃戠粶瀹夊叏涓庝汉宸ユ櫤鑳藉簲鐢ㄦ妧鏈帹骞夸腑蹇冪鏅钩鍙?

## 寮€鍙戣鏍间功锛堥潰鍚?AI Codex 路 鍥藉唴鍙敤 路 鍙惤鍦板師鍨嬶級

> 鐩爣锛氳 AI 鐩存帴鐢熸垚涓€涓彲杩愯鐨?Flask 椤圭洰锛屽寘鍚墠鍙?8+ 椤甸潰銆佸悗鍙板熀纭€椤甸潰銆佺湡瀹炴劅寮虹殑**妯℃嫙鏁版嵁**銆?*鍥藉唴鍙闂閾?*銆?*鍗＄墖涓庤疆鎾?*銆?*璺宠浆閫昏緫**涓?*鍒嗛〉**銆?
> 閲嶇偣锛氶〉闈㈣鈥滅湅璧锋潵寰堟弧鈥濓紝鎵€鏈夊閾惧湪鍥藉唴鍙闂紱瀹夊叏瀹炶返涓哄閾惧崰浣嶏紱瑙嗛/AI 搴旂敤璺宠浆鍚勮嚜瀹樼綉锛涗簰鍔ㄥ尯棰勭疆澶ч噺鏁版嵁銆?

------

## 0. 鎶€鏈爤涓庤繍琛?

- 璇█/妗嗘灦锛歅ython 3.10+锛孎lask 3.x锛孞inja2锛孊ootstrap 5锛圕DN锛?
- DB锛歋QLite锛堝崟鏂囦欢 `instance/app.db`锛?
- ORM锛歋QLAlchemy锛團lask-SQLAlchemy锛?
- 杩愯锛歚flask run`锛堝紑鍙戯級 / `gunicorn -w 2 "app:create_app()"`锛堢敓浜э級
- 鐩綍锛堝繀椤绘寜姝ょ粨鏋勭敓鎴愶級锛?

```
project_root/
  app/
    __init__.py
    config.py
    extensions.py         # db銆乵igrate銆乧srf绛?
    blueprints/
      main/               # 鍓嶅彴
        __init__.py
        routes.py
      admin/              # 鍚庡彴锛堢畝鐗堬級
        __init__.py
        routes.py
    models.py
    seed.py               # 鍐欏叆妯℃嫙鏁版嵁
    templates/
      base.html
      partials/           # 缁勪欢
        _navbar.html
        _footer.html
        _banner.html
        _article_card.html
        _video_card.html
        _aiapp_card.html
      main/
        index.html
        knowledge_list.html
        knowledge_detail.html
        frontier_list.html
        frontier_detail.html
        practice.html
        ai_apps.html
        videos.html
        community.html
        about.html
        auth_login.html
        auth_register.html
      admin/
        dashboard.html
        articles.html
        videos.html
        users.html
        comments.html
        stats.html
    static/
      css/style.css
      js/main.js
      img/banner1.jpg  # 鑻ョ敤鍗犱綅鍥撅紝鍙笉鐪熷疄瀛樺湪锛堢敤picsum锛?
  instance/              # SQLite 榛樿鐩綍
    app.db               # 杩愯鍚庣敓鎴?
  requirements.txt
  wsgi.py
  README.md
```

- `requirements.txt`锛堝浐瀹氱増鏈紝閬垮厤鍐茬獊锛夛細

```
Flask==3.0.2
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.7
Flask-WTF==1.2.1
WTForms==3.1.2
email-validator==2.1.0.post1
python-dotenv==1.0.1
gunicorn==22.0.0
```

- 鐜鍙橀噺锛堝彲閫夛級

```
FLASK_APP=app:create_app
FLASK_ENV=development
SECRET_KEY=change-me-please
DATABASE_URL=sqlite:///app.db
```

------

## 1. 閰嶇疆涓庢墿灞?

`app/config.py`

```
import os
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///app.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JSON_AS_ASCII = False
class DevConfig(Config): ...
class ProdConfig(Config): ...
```

`app/extensions.py`

```
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
```

`app/__init__.py`

```
from flask import Flask
from .extensions import db
from .config import DevConfig
from .blueprints.main import bp as main_bp
from .blueprints.admin import bp as admin_bp

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(DevConfig)
    db.init_app(app)
    with app.app_context():
        from . import models
        db.create_all()
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    return app
```

------

## 2. 鏁版嵁妯″瀷锛圫QLAlchemy锛?

`app/models.py`

```
from datetime import datetime
from .extensions import db

article_tag = db.Table(
    "article_tag",
    db.Column("article_id", db.Integer, db.ForeignKey("article.id")),
    db.Column("tag_id", db.Integer, db.ForeignKey("tag.id")),
)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nickname = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True)
    role = db.Column(db.String(20), default="user")  # user/author/admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), unique=True, nullable=False)

class Tag(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), unique=True, nullable=False)

class Article(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    summary = db.Column(db.Text)
    content = db.Column(db.Text)
    cover = db.Column(db.String(255))   # 鍗犱綅鍥鹃摼鎺?
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"))
    category = db.relationship("Category")
    author_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    author = db.relationship("User")
    tags = db.relationship("Tag", secondary=article_tag, backref="articles")

class Frontier(db.Model):  # 绉戞妧鍓嶆部鍔ㄦ€?
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text)
    published_on = db.Column(db.Date)
    source = db.Column(db.String(120))  # 鏉ユ簮/鍗曚綅
    cover = db.Column(db.String(255))

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    target_type = db.Column(db.String(20))  # "article" / "video"
    target_id = db.Column(db.Integer)       # 鏂囩珷鎴栬棰慖D
    user_nick = db.Column(db.String(50))
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    likes = db.Column(db.Integer, default=0)

class Video(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    source = db.Column(db.String(50))       # "Bilibili" / "绉戞櫘涓浗" / "浜烘皯缃戠鏅?
    url = db.Column(db.String(255), nullable=False)  # 澶栭儴璺宠浆
    cover = db.Column(db.String(255))
    views = db.Column(db.Integer, default=0)

class AIApp(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    logo = db.Column(db.String(10))         # 鐢╡moji鎴朇DN鍥?
    intro = db.Column(db.String(200))
    url = db.Column(db.String(255), nullable=False)
```

------

## 3. 妯℃嫙鏁版嵁锛坰eed锛?

`app/seed.py`锛?*蹇呴』鍐欏叆瓒抽噺鏁版嵁**锛氭枃绔犫墺12銆佸墠娌库墺10銆佽棰戔墺8銆丄I 搴旂敤鈮?0銆佽瘎璁衡墺20锛?

```
from datetime import date, datetime, timedelta
from .extensions import db
from .models import User, Category, Tag, Article, Frontier, Comment, Video, AIApp

def run_seed():
    db.drop_all(); db.create_all()

    # 鐢ㄦ埛
    u1 = User(nickname="绉戞櫘鐖卞ソ鑰?, email="a@demo.cn")
    u2 = User(nickname="AI杩?, email="b@demo.cn")
    u3 = User(nickname="閲嶅畨瀛﹀瓙", email="c@demo.cn")
    admin = User(nickname="绠＄悊鍛?, email="admin@demo.cn", role="admin")
    db.session.add_all([u1,u2,u3,admin])

    # 鍒嗙被
    cats = [Category(name=n) for n in ["缃戠粶瀹夊叏","浜哄伐鏅鸿兘","涓汉闃叉姢","搴旀€ョ鐞?,"绀句細鐑偣"]]
    db.session.add_all(cats)

    # 鏍囩
    tags = [Tag(name=n) for n in ["AI瀹夊叏","瀵嗙爜瀛?,"鏍″洯瀹夊叏","闅愮淇濇姢","搴旀€?,"璇堥獥闃茶寖","澶фā鍨?]]
    db.session.add_all(tags)

    # 鏂囩珷锛?2+锛?
    def art(title, cat, summary, content, tags_list, views, likes):
        a = Article(
            title=title, category=cat, summary=summary, content=content,
            cover=f"https://picsum.photos/seed/{hash(title)%999}/640/360",
            views=views, likes=likes, author=u1
        )
        a.tags = [t for t in tags if t.name in tags_list]
        db.session.add(a); return a

    text_long = (
      "銆愬璇汇€戞湰鏂囬潰鍚戝ぇ浼楋紝鐢ㄩ€氫織璇█瑙ｉ噴姒傚康涓庨闄╋紝骞剁粰鍑哄疄鎿嶅缓璁€俓n"
      "涓€銆佽儗鏅笌瀹氫箟\n浜屻€佸父瑙侀闄╃偣\n涓夈€佸浣曢槻鎶わ紙娓呭崟锛塡n鍥涖€佸欢浼搁槄璇讳笌鍙傝€冮摼鎺ワ紙鍥藉唴鍙闂級銆?
    )

    A = []
    A.append(art("濡備綍璇嗗埆甯歌鐨勭綉缁滆瘓楠楃煭淇?, cats[2], "鎬荤粨浼熀绔欑煭淇°€佷腑濂栭獥灞€銆佸啋鍏呭鏈嶇瓑濂楄矾銆?, text_long, ["璇堥獥闃茶寖","闅愮淇濇姢"], 1320, 88))
    A.append(art("浜哄伐鏅鸿兘濡備綍甯姪鍖荤敓璇婃柇鐤剧梾", cats[1], "AI 杈呭姪褰卞儚璇嗗埆鐨勯€氫織瑙ｉ噴涓庢渚嬨€?, text_long, ["澶фā鍨?], 980, 66))
    A.append(art("鏍″洯缃戠粶瀹夊叏闃叉姢鎸囧崡", cats[0], "璐﹀彿涓庡彛浠ゃ€乄IFI銆乁鐩樹笌缃戠洏瀹夊叏瑕佺偣銆?, text_long, ["鏍″洯瀹夊叏","闅愮淇濇姢"], 1500, 120))
    A.append(art("涓汉瀵嗙爜璁剧疆鐨勪簲涓鍖?, cats[2], "鍙ｄ护闀垮害銆佸鐢ㄣ€佸急鍙ｄ护涓?FA鎻愮ず銆?, text_long, ["闅愮淇濇姢","瀵嗙爜瀛?], 860, 53))
    A.append(art("AI缁樼敾鐨勫熀鏈師鐞?, cats[1], "鎵╂暎妯″瀷涓庨鏍艰縼绉荤殑绠€鍗曡В閲娿€?, text_long, ["澶фā鍨?], 740, 49))
    A.append(art("鍕掔储鐥呮瘨鏀诲嚮妗堜緥瑙ｈ", cats[0], "鎰熸煋璺緞涓庡浠?琛ヤ竵/婕旂粌寤鸿銆?, text_long, ["搴旀€?,"闅愮淇濇姢"], 1190, 77))
    A.append(art("AI鍦ㄤ氦閫氬嚭琛屼腑鐨勫簲鐢?, cats[1], "淇″彿浼樺寲銆佽溅璺崗鍚屻€佹櫤鑳介┚椹躲€?, text_long, ["澶фā鍨?], 520, 31))
    A.append(art("ARP 娆洪獥涓庨槻寰?, cats[0], "鍘熺悊绀烘剰涓庨槻鎶ゆ€濊矾銆?, text_long, ["鏍″洯瀹夊叏"], 680, 41))
    A.append(art("AI璇煶鍚堟垚涓庝俊鎭畨鍏ㄩ闄?, cats[1], "浼€犻煶棰戜笌绀惧伐娆鸿瘓椋庨櫓銆?, text_long, ["AI瀹夊叏","闅愮淇濇姢"], 870, 52))
    A.append(art("鎻愬崌涓汉淇℃伅淇濇姢鎰忚瘑", cats[2], "鏁版嵁鏈€灏忓寲銆佹巿鏉冪鐞嗕笌璁惧鍔犲瘑銆?, text_long, ["闅愮淇濇姢"], 730, 40))
    A.append(art("搴旀€ユ紨缁冪鏅細鏍″洯鏂綉濡備綍搴斿", cats[3], "鏂綉/涓柇婕旂粌鐨勭粍缁囦笌娌熼€氥€?, text_long, ["搴旀€?], 610, 36))
    A.append(art("绀句細鐑偣锛欰I+鍙嶈瘓鐨勫疄璺?, cats[4], "鑱斿姩杩愯惀鍟?鍏畨/骞冲彴鐨勯鎺с€?, text_long, ["璇堥獥闃茶寖","AI瀹夊叏"], 990, 58))

    # 绉戞妧鍓嶆部锛?0+锛?
    def fr(title, days_ago, source):
        db.session.add(Frontier(
          title=title, body="绠€杩拌繘灞曘€佸簲鐢ㄦ柟鍚戜笌瀵逛骇涓?鏁欒偛鐨勬剰涔夈€?,
          published_on=date.today()-timedelta(days=days_ago),
          source=source, cover=f"https://picsum.photos/seed/{hash(title)%888}/640/360"
        ))
    fr("鍥戒骇瀵嗙爜绠楁硶 SM4 鍦ㄦ斂鍔＄郴缁熸帹骞?, 10, "琛屼笟鍔ㄦ€?)
    fr("AI澶фā鍨嬪姪鍔涘弽鐢典俊璇堥獥鏂板疄璺?, 13, "閲嶅簡妗堜緥")
    fr("閲嶅簡甯傚惎鍔ㄢ€淎I+瀹夊叏鈥濈ず鑼冮」鐩?, 20, "甯傜骇椤圭洰")
    fr("鏁板瓧瀛敓鍦ㄥ簲鎬ユ紨缁冧腑鐨勫簲鐢?, 24, "搴旀€ョ鐞?)
    fr("杈圭紭璁＄畻涓?G璧嬭兘鏅鸿兘鍒堕€?, 30, "宸ヤ俊鍦烘櫙")
    fr("AI璧嬭兘鏅烘収鏍″洯锛氭暟鎹不鐞嗕笌瀹夊叏", 35, "鏁欒偛淇℃伅鍖?)
    fr("鍖哄潡閾惧湪鏁版嵁婧簮涓殑搴旂敤", 38, "浜т笟浜掕仈缃?)
    fr("鍥戒骇鎿嶄綔绯荤粺瀹夊叏鍔犲浐鎶€鏈獊鐮?, 45, "淇″垱鐢熸€?)
    fr("澶欰gent 鍗忓悓鑷姩鍖栨笚閫忔祴璇曟帰绱?, 50, "鐮旂┒杩涘睍")
    fr("浜戠涓撳+鏈湴鏈嶅姟鐨勫簲鎬ュ搷搴旀ā寮?, 55, "鎺ㄥ箍涓績椤圭洰")

    # 瑙嗛锛?+锛夆€?澶栭摼鍧囦负鍥藉唴骞冲彴锛堢ず鎰忕敤鍗犱綅閾炬帴锛?
    V = [
      ("5鍒嗛挓浜嗚В浜哄伐鏅鸿兘","Bilibili","https://www.bilibili.com/"),
      ("缃戠粶瀹夊叏瀹ｄ紶鍛ㄧ壒鍒妭鐩?,"Bilibili","https://www.bilibili.com/"),
      ("AI鍦ㄥ尰鐤椾腑鐨勫簲鐢?,"绉戞櫘涓浗","https://www.kepuchina.cn/"),
      ("濡備綍淇濇姢涓汉闅愮鏁版嵁","Bilibili","https://www.bilibili.com/"),
      ("AI璧嬭兘鏅烘収鍩庡競","浜烘皯缃戠鏅?,"https://science.people.com.cn/"),
      ("搴旀€ョ鐞嗙鏅細閬囧埌鍦伴渿鎬庝箞鍔?,"Bilibili","https://www.bilibili.com/"),
      ("AI涓庢暀鑲诧細涓€у寲瀛︿範瀹炶返","Bilibili","https://www.bilibili.com/"),
      ("閲忓瓙瀹夊叏鍩虹绉戞櫘","绉戞櫘涓浗","https://www.kepuchina.cn/")
    ]
    for t, s, u in V:
        db.session.add(Video(
          title=t, source=s, url=u,
          cover=f"https://picsum.photos/seed/{hash(t)%777}/640/360", views=100+hash(t)%500
        ))

    # AI 搴旂敤锛?0+锛夆€?鍥藉唴鍙敤鎴栧浗鍐呭搧鐗?
    AIAPPS = [
      ("璁鏄熺伀澶фā鍨?,"馃","闈㈠悜鏁欒偛涓庢斂浼佺殑涓枃澶фā鍨?,"https://xinghuo.xfyun.cn"),
      ("鐧惧害鏂囧績涓€瑷€","鈽侊笍","鐢熸垚寮廇I骞冲彴","https://yiyan.baidu.com"),
      ("鍗庝负鐩樺彜澶фā鍨?,"馃","浜т笟绾уぇ妯″瀷","https://www.huaweicloud.com/pangu"),
      ("360瀹夊叏澶фā鍨?,"馃敀","缃戠粶瀹夊叏鍦烘櫙澶фā鍨?,"https://ai.360.cn"),
      ("闃块噷閫氫箟鍗冮棶","馃搳","鍔炲叕涓庡紑鍙戣緟鍔?,"https://tongyi.aliyun.com"),
      ("鍟嗘堡鏃ユ棩鏂?,"馃寑","澶氭ā鎬佺敓鎴?,"https://www.sensetime.com/cn"),
      ("鐧惧害椋炴〃Paddle","馃О","鍥戒骇娣卞害瀛︿範妗嗘灦","https://www.paddlepaddle.org.cn"),
      ("鍗庝负鏄囨€滿indSpore","馃敡","AI璁＄畻妗嗘灦","https://www.mindspore.cn"),
      ("鏃疯澶╁厓","馃З","AI寮€鍙戞鏋?,"https://www.megvii.com"),
      ("鑵捐娣峰厓","馃€?,"閫氱敤澶фā鍨?,"https://hunyuan.tencent.com")
    ]
    for name, logo, intro, url in AIAPPS:
        db.session.add(AIApp(name=name, logo=logo, intro=intro, url=url))

    # 璇勮锛?0+锛屾寕鍒拌嫢骞叉枃绔犱笌瑙嗛涓婏級
    def cm(target_type, target_id, nick, content, likes):
        db.session.add(Comment(
            target_type=target_type, target_id=target_id,
            user_nick=nick, content=content, likes=likes
        ))
    comments_texts = [
      ("杩欑瘒鏂囩珷寰堝疄鐢紝瀛︿細璇嗗埆璇堥獥鐭俊浜嗭紒", 18),
      ("閲忓瓙璁＄畻褰卞搷鐨勯儴鍒嗚寰楅€氫織鏄撴噦銆?, 9),
      ("AI鍜屾暀鑲茬殑缁撳悎妗堜緥寰堟湡寰呮洿澶氥€?, 7),
      ("瀵嗙爜璁剧疆璇尯鎬荤粨寰楀緢濂斤紝杞彂缁欏悓瀛︺€?, 11),
      ("瑙嗛璁插緱寰堟竻妤氾紝鎺ㄨ崘锛?, 6),
      ("闅愮淇濇姢寤鸿鎸鸿惤鍦扮殑銆?, 5),
      ("鏍″洯WiFi瀹夊叏閮ㄥ垎瑕佺粰鍚屽浠噸鐐圭湅銆?, 4),
      ("搴旀€ユ紨缁冪殑娴佺▼鍥句笉閿欍€?, 3)
    ]
    for i, a in enumerate(A[:6], start=1):
        for text, lk in comments_texts[:3]:
            cm("article", a.id, f"鐢ㄦ埛{i}", text, lk)

    for i in range(1,5):
        cm("video", i, f"瑙備紬{i}", "璁茶В鍒颁綅锛岀偣璧烇紒", 5+i)

    db.session.commit()
```

> 杩愯濉厖锛氬湪 `create_app()` 鍚庡彴鍛戒护鎴栫畝鍗曡剼鏈噷瀵煎叆骞舵墽琛?`run_seed()`銆?

------

## 4. 鍓嶅彴璺敱锛圔lueprint: `main`锛?

`app/blueprints/main/routes.py`锛堝繀椤诲疄鐜颁互涓嬬鐐癸級

- `/`锛堥椤碉級
  - 鏁版嵁锛氳疆鎾?3鈥? 鍥撅紙鐩存帴鍦ㄦā鏉块噷鐢?picsum锛夈€佹渶鏂版枃绔狅紙鎸?`created_at` DESC 鍓?5锛夈€佺儹闂ㄦ帹鑽愶紙鎸?`views` DESC 鍓?5锛?
- `/knowledge`锛堢鏅垪琛紝鍙?`?cat=`銆乣?page=`锛?
- `/knowledge/<int:article_id>`锛堟枃绔犺鎯咃紝搴曢儴鎺ㄨ崘鍚屽垎绫?3 绡囷紝甯﹁瘎璁哄垪琛紝鐐硅禐/闃呰閲忔ā鎷燂細杩涘叆鏃?`views += 1`锛?
- `/frontier`锛堝墠娌垮姩鎬佸垪琛紝鎸?`published_on` DESC锛?
- `/frontier/<int:frontier_id>`锛堝姩鎬佽鎯咃級
- `/practice`锛堝畨鍏ㄥ疄璺佃鏄庨〉锛屾寜閽烦杞閾撅細鐣?`#` 鎴?`/practice/go`锛?
- `/ai-apps`锛圓I 搴旂敤鍗＄墖锛歭ogo+鍚嶇О+绠€浠?鎸夐挳锛屾寜閽负澶栭摼 `AIApp.url`锛屾柊绐楀彛锛?
- `/videos`锛堣棰戝垪琛ㄩ〉锛屽崱鐗囩偣鍑诲閾捐烦杞埌 B 绔?绉戞櫘涓浗锛?
- `/community`锛堜簰鍔ㄤ氦娴侊細姹囨€绘渶杩戞枃绔犺瘎璁轰笌闂瓟锛堥棶绛斿彲闈欐€佸啓鍦ㄦā鏉匡級锛?
- `/about`锛堝叧浜庝腑蹇冿細鎸変綘缁欑殑鏂囨湰鏁寸悊涓烘寮忔帓鐗堬級
- `/login`銆乣/register`锛堥潤鎬佽〃鍗曢〉锛岄潪蹇呴』鐧诲綍锛屾紨绀轰负涓伙級

> **鍒嗛〉**锛歚/knowledge` 涓?`/frontier`銆乣/videos` 鏀寔 `?page=1&per_page=9`銆?
> **绛涢€?*锛歚/knowledge?cat=缃戠粶瀹夊叏`銆?

------

## 5. 鍚庡彴锛圔lueprint: `admin`锛屾紨绀虹骇锛?

- `/admin/`锛堜华琛ㄧ洏锛氭枃绔犳暟銆佽棰戞暟銆佺敤鎴锋暟銆佹€昏瘎璁烘暟锛屽崱鐗?+ 鍋囨姌绾垮浘 SVG 鎴栧崰浣嶅浘锛?
- `/admin/articles`锛堣〃鏍煎垪鍑烘枃绔狅細鏍囬銆佸垎绫汇€佹祻瑙堥噺銆佸垱寤烘椂闂达紱椤堕儴鏈夆€滄柊澧炴枃绔犫€濇寜閽€旇烦杞埌鏂板琛ㄥ崟椤靛彲鐪佺暐锛屾垨寮瑰嚭妯℃€佹浣嗕笉蹇呯湡姝ｄ繚瀛橈級
- `/admin/videos`锛堝閾捐棰戠鐞嗭細鍚屼笂锛屽睍绀哄垪琛ㄤ负涓伙級
- `/admin/users`锛堝彧璇诲垪琛細鏄电О銆侀偖绠便€佽鑹诧級
- `/admin/comments`锛堣瘎璁哄垪琛紝鎻愪緵鈥滃垹闄も€濇寜閽彲涓嶅疄鐜帮級
- `/admin/stats`锛堥潤鎬佺粺璁￠〉锛歍OP5 鐑棬鏂囩珷/瑙嗛琛ㄦ牸 + 鍋囧浘琛級

> 鍚庡彴浠呯敤浜庢鏌ュ睍绀猴紝涓嶅己鍒跺疄鐜板鍒犳敼锛?*鐣岄潰瀹屾暣鍗冲彲**銆?

------

## 6. 妯℃澘涓庣粍浠?

- `templates/base.html`锛氬寘鍚?`<head>`銆丅ootstrap5 CDN銆佸叏灞€ `style.css`銆乣_navbar.html`銆乣_footer.html`銆乣{% block content %}`銆?
- 缁勪欢锛?
  - `_navbar.html`锛氬鑸€佹悳绱㈡锛堜笉蹇呭疄鐜版悳绱級銆佲€滅櫥褰?娉ㄥ唽鈥?
  - `_footer.html`锛氬弸鎯呴摼鎺ワ紙涓浗绉戞櫘缃戙€佸浗瀹剁綉缁滃畨鍏ㄥ浼犲懆锛夈€佺増鏉冦€佽仈绯绘柟寮忥紙璧佃€佸笀 15696358098銆佸湴鍧€ 閲嶅簡甯備竾宸炲尯锛?
  - `_banner.html`锛氶椤佃疆鎾紙3鈥? slides锛屾爣棰?鍓爣棰?鎸夐挳锛?
  - `_article_card.html`锛氭枃绔犲崱鐗囷紙灏侀潰銆佹爣棰樸€佹憳瑕併€佹祻瑙堥噺/鐐硅禐锛?
  - `_video_card.html`锛氳棰戝崱鐗囷紙灏侀潰銆佹潵婧愬窘鏍囥€佽烦杞閾撅級
  - `_aiapp_card.html`锛欰I 搴旂敤鍗＄墖锛坋moji logo + 鍚嶇О + 绠€浠?+ 澶栭摼锛?
- 瑙嗚锛氫富棰樿壊娣辫摑锛?0d1b2a锛? 楂樹寒钃濓紙#1b6cf0锛? 鎴愬姛缁匡紙#20c997锛夛紱鍗＄墖闃村奖 `shadow-sm`銆?

------

## 7. 鍏抽敭椤甸潰缁嗗寲

### 7.1 棣栭〉 `main/index.html`

- 缁撴瀯锛欱anner 鈫?涓績绠€浠?120瀛?鈫?鈥滃洓澶у叆鍙ｅ崱鐗団€濓紙缃戠粶瀹夊叏绉戞櫘 / AI搴旂敤灞曠ず / 绉戞妧鍓嶆部 / 瑙嗛涓績锛夆啋 鏈€鏂版枃绔狅紙5锛夆啋 鐑棬鎺ㄨ崘锛?锛夆啋 椤佃剼
- Banner 鏂囨锛堝啓姝伙級锛?
  1. 瀹堟姢缃戠粶瀹夊叏锛屽叡寤烘櫤鑳芥湭鏉?
  2. 浜哄伐鏅鸿兘璧嬭兘鏁欒偛涓庝骇涓?
  3. 鎴愭灉鎺ㄥ箍 路 鏈嶅姟鍖哄煙

### 7.2 绉戞櫘鍒楄〃 `main/knowledge_list.html`

- 椤堕儴鍒嗙被 pill锛屽綋鍓嶅垎绫婚珮浜?
- 3 鍒楀崱鐗囩綉鏍硷紝鍗＄墖浣跨敤 `_article_card.html`
- 椤靛熬鍒嗛〉鍣紙涓婁竴椤?涓嬩竴椤碉級

### 7.3 绉戞櫘璇︽儏 `main/knowledge_detail.html`

- 鏍囬銆佷綔鑰呮樀绉般€佸彂甯冩椂闂达紙`created_at.strftime("%Y-%m-%d")`锛?
- 姝ｆ枃锛坄white-space: pre-wrap` 鏀寔鎹㈣锛?
- 鏍囩琛岋紙badge锛?
- 鐐硅禐灞曠ず锛堥潤鎬侊紝鎴栧姞 `?like=1` 绠€鏄?1锛?
- 鈥滅浉鍏虫帹鑽愨€濓細鍚岀被 3 绡囷紙涓嶅寘鍚嚜韬級
- 璇勮鍖猴紙鎸?`Comment.target_type=="article" and target_id==article.id"` 灞曠ず锛屽垪琛ㄢ墺6锛?
- 鍙充晶渚ф爮锛堝彲閫夛級锛氱儹闂ㄦ枃绔犲墠 5

### 7.4 鍓嶆部鍒楄〃/璇︽儏 `frontier_list.html` / `frontier_detail.html`

- 鍒楄〃鎸?`published_on` DESC锛屽崱鐗囨樉绀烘棩鏈熶笌鏉ユ簮
- 璇︽儏鍚皝闈㈠崰浣嶅浘 + 姝ｆ枃锛堢煭锛? 鈥滃弬鑰冮摼鎺モ€濓紙鍐欎腑鍥界鏅綉涓婚〉浣滅ず鎰忥級

### 7.5 瀹夊叏瀹炶返 `practice.html`

- 涓€娈佃鏄庯紙2~3 琛岋級
- 涓绘寜閽細[杩涘叆瀹炶骞冲彴] 鈫?澶栭摼 `href="#"`锛?*淇濈暀 id="practice-link" 鏂逛究鍚庢湡鏇挎崲**锛?
- 娆℃寜閽細杩斿洖棣栭〉

### 7.6 AI 搴旂敤 `ai_apps.html`

- 2~4 鍒楀崱鐗囩綉鏍硷紝浣跨敤 `_aiapp_card.html`
- 鍗＄墖鐐瑰嚮鈥滆闂畼缃戔€濆湪鏂扮獥鍙ｆ墦寮€锛坄target="_blank" rel="noopener"`锛?

### 7.7 瑙嗛涓績 `videos.html`

- 3 鍒楀崱鐗囷紝鏉ユ簮鏄剧ず瑙掓爣锛圔ilibili/绉戞櫘涓浗/浜烘皯缃戠鏅級
- 鐐瑰嚮鏁村崱璺冲閾撅紙`<a class="stretched-link">`锛?

### 7.8 浜掑姩浜ゆ祦 `community.html`

- 涓婏細璇勮娴侊紙鏈€杩?10~12 鏉★紝娣峰悎鏂囩珷/瑙嗛锛?
- 涓嬶細闂瓟锛堥潤鎬?4 缁?Q/A锛岀洿鎺ュ啓 HTML锛?
- 澶囨敞锛氫笉鎻愪緵鈥滃彂璇勮鈥濆叆鍙ｏ紙閬垮厤鍚庣瀹炵幇锛夛紝浠呭睍绀?

### 7.9 鍏充簬涓績 `about.html`

- 鏍囬锛氶噸瀹夌綉缁滃畨鍏ㄤ笌浜哄伐鏅鸿兘搴旂敤鎶€鏈帹骞夸腑蹇?
- 鍙ｅ彿锛氬叡寤哄叡浜?路 铻嶅悎鍒涙柊 路 鏈嶅姟鍖哄煙
- 鍒嗚妭锛?
  - 涓績绠€浠嬶紙鎸変綘缁欑殑娈佃惤锛屾敞鎰忔柇鍙ヤ笌绠€浣撴牎瀵癸級
  - 缁勭粐鏋舵瀯锛堜富浠昏礋璐ｅ埗锛涗富浠诲姙鍏锛涙妧鏈鍛樹細锛涗富浠伙細璋姴鏉撅紱鍓富浠伙紱鍓富浠伙紱鎶€鏈鍛樹細涓讳换锛氳€胯吹瀹侊紱濮斿憳锛涘鍛橈級
  - 鍏卞缓鍗曚綅锛堥噸搴嗗畨鍏ㄦ妧鏈亴涓氬闄€佷笁鍏浂鏁板瓧瀹夊叏绉戞妧闆嗗洟鏈夐檺鍏徃銆侀噸搴嗗競涓囧窞鍖哄ぇ鏁版嵁搴旂敤鍙戝睍绠＄悊灞€锛?
  - 鑱旂郴鏂瑰紡锛堣仈绯讳汉锛氳档鑰佸笀锛涚數璇濓細15696358098锛涘湴鍧€锛氶噸搴嗗競涓囧窞鍖猴級
- 鍙充晶淇℃伅鍗★細鍔炲叕鍦板潃 & 鐢佃瘽

------

## 8. CSS/JS 瑕佹眰

- 浣跨敤 Bootstrap 5 CDN锛堜笉寮曠涓夋柟涓婚锛?
- `static/css/style.css`锛?
  - 杞挱鏍囬鍔犲崐閫忔槑搴曪紙鎻愰珮鍙鎬э級
  - 鍗＄墖 hover 鐣ユ斁澶?`transform: scale(1.01)`
  - 闀挎枃娈佃惤 `line-height: 1.8`
- `static/js/main.js`锛氶鐣欑┖鍑芥暟 `replacePracticeLink(url)` 鐢ㄤ簬鍚庢湡鏇挎崲澶栭摼銆?

```
function replacePracticeLink(url){
  const a = document.getElementById('practice-link');
  if(a){ a.href = url; }
}
```

------

## 9. 鍙闂閾炬竻鍗曪紙鍏ㄩ儴鍥藉唴鍙墦寮€锛?

- 璧勮/绉戞櫘锛?
  - 涓浗绉戞櫘缃戯細[https://www.kepuchina.cn]()
  - 浜烘皯缃戠鏅細[https://science.people.com.cn]()
  - 鍥藉缃戠粶瀹夊叏瀹ｄ紶鍛紙鎼滅储鐪佺骇缃戠珯鍗冲彲锛?
- 瑙嗛鍗犱綅锛?
  - 鍝斿摡鍝斿摡锛歔https://www.bilibili.com]()
- AI 搴旂敤锛?
  - 璁鏄熺伀锛歔https://xinghuo.xfyun.cn]()
  - 鏂囧績涓€瑷€锛歔https://yiyan.baidu.com]()
  - 鍗庝负鐩樺彜锛歔https://www.huaweicloud.com/pangu]()
  - 360 瀹夊叏澶фā鍨嬶細[https://ai.360.cn]()
  - 閫氫箟鍗冮棶锛歔https://tongyi.aliyun.com]()
  - 椋炴〃锛歔https://www.paddlepaddle.org.cn]()
  - MindSpore锛歔https://www.mindspore.cn]()
  - 鏃疯锛歔https://www.megvii.com]()
  - 鍟嗘堡锛歔https://www.sensetime.com/cn]()
  - 鑵捐娣峰厓锛歔https://hunyuan.tencent.com]()

> 鑻ユ鏌ョ幆澧冩棤缃戯紝鍓嶇鎸夐挳浠嶅睍绀轰负鈥滃彲璺宠浆澶栭摼鈥濈殑鐘舵€佸嵆鍙紱涓嶅己鍒舵墦寮€銆?

------

## 10. 鍙敤鎬т笌妫€鏌ヨ鐐癸紙楠屾敹鏍囧噯锛?

- **棣栭〉**锛欱anner 鑳藉垏鎹紱鈥滄渶鏂版枃绔?鐑棬鎺ㄨ崘鈥濆悇鈮?锛涚畝浠?鍏ュ彛鍗＄墖榻愬叏銆?
- **绉戞櫘鐭ヨ瘑**锛氬垪琛ㄥ垎椤靛彲鐐癸紱璇︽儏椤靛寘鍚爣绛俱€佺浉鍏虫帹鑽愩€佲墺6鏉¤瘎璁猴紱娴忚閲忚繘鍏ュ嵆+1銆?
- **绉戞妧鍓嶆部**锛氬垪琛ㄢ墺10锛岃鎯呴〉鍚棩鏈熴€佹潵婧愩€佸皝闈€?
- **瀹夊叏瀹炶返**锛氳鏄?鎸夐挳锛涙寜閽繚鐣?`id="practice-link"`锛堝彲涓€閿浛鎹級銆?
- **AI 搴旂敤**锛氬崱鐗団墺10锛屽閾炬柊绐楀彛鎵撳紑銆?
- **瑙嗛涓績**锛氬崱鐗団墺8锛岀偣鍑昏烦杞閾俱€?
- **浜掑姩浜ゆ祦**锛氳瘎璁衡墺20锛堟枃绔?瑙嗛娣峰悎锛夛紝闂瓟鈮? 缁勩€?
- **鍏充簬涓績**锛氬洓鑺傚唴瀹癸紙绠€浠?鏋舵瀯/鍏卞缓鍗曚綅/鑱旂郴鏂瑰紡锛? 渚ф爮淇℃伅鍗°€?
- **鍚庡彴**锛氫华琛ㄧ洏鍗＄墖鏁板瓧鏄剧ず锛涘垪琛ㄨ〃鏍奸綈鍏紱缁熻椤垫湁 TOP 琛紙鍋囨暟鎹彲锛夈€?
- **鏍峰紡**锛氬崱鐗囨暣榻愩€佷腑鏂囧瓧浣撻粯璁ゃ€佺Щ鍔ㄧ涓嶅穿锛圔ootstrap 缃戞牸锛夈€?

------

## 11. README锛堢敓鎴愶級

鍦?`README.md` 涓啓鍏ワ細

```
# 閲嶅畨缃戠粶瀹夊叏涓庝汉宸ユ櫤鑳藉簲鐢ㄦ妧鏈帹骞夸腑蹇?绉戞櫘骞冲彴

## 蹇€熷紑濮?
python -m venv .venv
. .venv/bin/activate  # Windows 鐢?.venv\Scripts\activate
pip install -r requirements.txt

export FLASK_APP=app:create_app
python -c "from app.seed import run_seed; from app import create_app; app=create_app(); from app.extensions import db; db.init_app(app); run_seed()"
flask run

## 璁块棶
鍓嶅彴锛歨ttp://127.0.0.1:5000
鍚庡彴锛歨ttp://127.0.0.1:5000/admin
```

------

## 12. 棰濆缁嗚妭锛堜究浜?AI 姝ｇ‘瀹炵幇锛?

- **涓枃 URL 鍙傛暟**锛氬垎绫绘煡璇?`?cat=缃戠粶瀹夊叏` 鏃堕渶 `urllib.parse.quote_plus`锛圝inja 涓洿鎺ヨ緭鍑哄嵆鍙紝鍚庣鐢?`request.args.get("cat")`锛夈€?
- **鏃堕棿鏄剧ず**锛氱粺涓€ `YYYY-MM-DD`銆?
- **瀹夊叏**锛氭棤闇€娉ㄥ唽鐧诲綍鍔熻兘钀藉湴锛宍/login`銆乣/register` 浠呴潤鎬佽〃鍗曪紙闃叉妫€鏌ユ椂鍗″湪鍚庣閫昏緫锛夈€?
- **缂栫爜**锛氱‘淇濇ā鏉?`<meta charset="utf-8">`锛孎lask `JSON_AS_ASCII=False`銆
