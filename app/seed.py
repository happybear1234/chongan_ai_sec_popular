from datetime import date, datetime, timedelta

from .extensions import db
from .models import (
    AIApplication,
    AdminUser,
    Article,
    Comment,
    CommunityQA,
    Frontier,
    Partner,
    SiteStat,
    User,
    Video,
)


def run_seed():
    db.create_all()

    _clear_tables()
    _seed_articles()
    _seed_frontiers()
    _seed_videos()
    _seed_ai_apps()
    _seed_comments()
    _seed_qas()
    _seed_stats()
    _seed_partners()
    _seed_users()
    _seed_admin()

    db.session.commit()
    print("Seed data inserted successfully.")


def _clear_tables():
    for model in [Comment, CommunityQA, Video, AIApplication, Frontier, Article, SiteStat, Partner, User, AdminUser]:
        db.session.query(model).delete()
    db.session.commit()


def _seed_articles():
    base_date = date.today()
    data = [
        ("校园网络安全基础设施巡检手册",
         "梳理校园网常见风险点与日常巡检表，帮助信息中心开展自查。",
         [
             "校园网络安全工作需要常态化、系统化推进。本手册围绕拓扑梳理、设备固件、日志留存等 8 个方面梳理检查要点。",
             "建议每季度开展一次全网资产扫描，及时更新安全策略，并结合国家网络安全宣传周主题开展专题教育。",
         ],
         "网络安全基础",
         ["校园网", "安全巡检", "信息化"],
         "https://picsum.photos/seed/article1/960/420",
         "运营支持组",
         2,
         386,
         True,
         True),
        ("AI 辅助态势感知平台部署要点",
         "介绍高校部署 AI 态势感知平台的总体架构与实施流程。",
         [
             "AI 技术可以辅助安全运营人员快速识别异常流量。部署前需梳理数据来源，明确日志采集范围与隐私保护措施。",
             "平台上线后，建议通过可视化大屏展示重点指标，定期组织培训让值守人员熟悉告警分类和处置流程。",
         ],
         "人工智能应用",
         ["态势感知", "人工智能", "运营中心"],
         "https://picsum.photos/seed/article2/960/420",
         "技术委员会",
         4,
         512,
         True,
         True),
        ("数据安全分类分级实施路径",
         "结合教育行业数据特点，提出分类分级落地的关键流程与模板。",
         [
             "数据安全治理建议从明确业务场景入手，按敏感程度划分数据等级，并建立访问授权审批制度。",
             "可参考《数据安全法》《个人信息保护法》要求，制定数据出境、共享的审批条件，建立定期复核机制。",
         ],
         "数据安全",
         ["数据安全", "分类分级", "制度建设"],
         "https://picsum.photos/seed/article3/960/420",
         "数据治理组",
         6,
         458,
         True,
         False),
        ("人工智能赋能智慧校园实践案例",
         "盘点重庆地区学校在智慧课堂、资源管理、学习分析方面的实践。",
         [
             "智慧校园项目可通过智能排课、学习行为分析、AI 翻译等应用提升师生体验。",
             "实践显示，结合本地化需求制定数据治理体系，有助于保障 AI 应用安全可靠。",
         ],
         "人工智能应用",
         ["智慧校园", "案例", "学习分析"],
         "https://picsum.photos/seed/article4/960/420",
         "产业服务组",
         8,
         305,
         False,
         True),
        ("区县政务云安全加固建议",
         "从身份管理、边界防护、主机加固三个维度给出操作建议。",
         [
             "政务云应建立统一身份认证平台，加强多因素登录，并对关键管理员账户实施审批流程。",
             "同时强化边界防护策略与主机安全加固，确保日志集中留存不少于 180 天。",
         ],
         "网络安全基础",
         ["政务云", "身份管理", "主机安全"],
         "https://picsum.photos/seed/article5/960/420",
         "中心顾问组",
         9,
         278,
         False,
         False),
        ("工业互联网安全合规要点",
         "解析国家工业互联网创新发展工程对安全体系的要求。",
         [
             "工业企业需按照“资产、漏洞、威胁、处置”四步法建立持续监测体系。",
             "建议与区域安全运营中心共享威胁情报，实现跨企业协同防御。",
         ],
         "产业实践",
         ["工业互联网", "威胁情报", "合规"],
         "https://picsum.photos/seed/article6/960/420",
         "行业合作部",
         11,
         342,
         False,
         False),
        ("AI 可信治理政策速览",
         "梳理国家层面人工智能治理相关政策要点，为企业合规提供参考。",
         [
             "政策重点强调算法安全、数据合规、伦理审查、分类分级管理等内容。",
             "建议企业设立跨部门治理小组，定期评估算法风险并公开透明说明。",
         ],
         "政策法规",
         ["AI治理", "政策解读", "算法安全"],
         "https://picsum.photos/seed/article7/960/420",
         "政策研究室",
         12,
         268,
         False,
         False),
        ("教育行业数据备份与容灾方案",
         "介绍多地市教育云灾备体系建设经验。",
         [
             "建立“本地备份+异地灾备+云上副本”的多层架构，可保障核心系统连续运行。",
             "定期开展恢复演练，明确最短恢复时间与最长数据丢失时限。",
         ],
         "数据安全",
         ["容灾", "备份", "教育云"],
         "https://picsum.photos/seed/article8/960/420",
         "运维支撑中心",
         14,
         221,
         False,
         False),
        ("网络安全宣传周活动策划指南",
         "提供活动主题、流程设计、宣传素材建议，便于学校落地执行。",
         [
             "宣传周可设置“安全课堂”“案例巡展”“技能挑战”等模块，结合线上线下形式。",
             "通过社交媒体、校园广播等渠道扩大影响力，及时总结发布活动成效。",
         ],
         "宣传教育",
         ["宣传周", "活动策划", "校园"],
         "https://picsum.photos/seed/article9/960/420",
         "宣传推广组",
         15,
         198,
         False,
         False),
        ("企业数字化项目安全评估清单",
         "面向中小企业提供上线前安全评估的关键检查项。",
         [
             "清单涵盖账号管理、数据分类、接口安全、第三方服务评估等 15 条。",
             "建议聘请有资质的安全服务商开展第三方评估，形成整改闭环。",
         ],
         "产业实践",
         ["中小企业", "安全评估", "数字化"],
         "https://picsum.photos/seed/article10/960/420",
         "企业服务中心",
         17,
         187,
         False,
         False),
        ("高校 AI 创新实验室建设经验",
         "总结实验室空间规划、硬件配置、课程运营的关键要点。",
         [
             "建议按照“展示区+实践区+直播区+会议区”划分空间，方便多场景使用。",
             "课程应与行业合作伙伴共建，针对学生兴趣设置项目制学习任务。",
         ],
         "人工智能应用",
         ["实验室", "教学改革", "人才培养"],
         "https://picsum.photos/seed/article11/960/420",
         "教学支持组",
         18,
         233,
         False,
         False),
        ("AI 安全测试常用工具介绍",
         "介绍对抗样本检测、模型压测、数据脱敏等常用工具。",
         [
             "AI 安全测试可从数据安全、模型安全、系统安全三个维度持续推进。",
             "推荐结合自动化脚本与人工评估，建立持续测试机制。",
         ],
         "人工智能应用",
         ["安全测试", "对抗样本", "模型安全"],
         "https://picsum.photos/seed/article12/960/420",
         "安全实验室",
         19,
         260,
         False,
         True),
    ]

    articles = []
    for item in data:
        articles.append(
            Article(
                title=item[0],
                summary=item[1],
                body=_wrap_paragraphs(item[2]),
                category=item[3],
                tags=",".join(item[4]),
                banner_image=item[5],
                author=item[6],
                published_on=base_date - timedelta(days=item[7]),
                views=item[8],
                is_featured=item[9],
                is_hot=item[10],
            )
        )
    db.session.bulk_save_objects(articles)


def _seed_frontiers():
    base_date = date.today()
    topics = [
        ("国家东数西算重庆枢纽算力调度新进展", "人民网", "介绍东数西算工程重庆枢纽在算力调度和绿色能源方面的新成果。"),
        ("国内首个工业控制大模型发布", "科普中国", "解析工业大模型在装备制造与流程工业中的应用场景。"),
        ("教育部推动 AI 助教应用试点", "中国教育报", "梳理试点学校的课堂互动与作业批改实践。"),
        ("人工智能安全标准体系加速完善", "中国科普网", "介绍最新发布的 AI 安全国家标准体系。"),
        ("成渝地区共建网络安全实训基地", "重庆日报", "报道成渝两地在网络安全人才培养方面的合作。"),
        ("数据要素市场化改革落地案例", "新华网", "分享多地推进公共数据授权运营的经验。"),
        ("AI 辅助医疗影像技术突破", "健康报", "呈现 AI 在医疗影像诊断中的新成果。"),
        ("国产数据库在政务场景全面替换", "人民邮电报", "介绍数据库国产化替代的实施路径。"),
        ("车路云一体化示范区上线", "重庆广电", "展示智慧交通在渝北的试点场景。"),
        ("金融行业零信任实践案例", "经济参考报", "解析银行业构建零信任体系的关键措施。"),
        ("AI+农业助力智慧种植", "新华网", "介绍智慧农业监测与精准灌溉案例。"),
        ("量子安全通信与政务专网融合探索", "科技日报", "关注量子安全通信在政务网络的试点。"),
    ]

    frontiers = []
    for idx, (title, source, summary) in enumerate(topics, start=1):
        frontiers.append(
            Frontier(
                title=title,
                source=source,
                summary=summary,
                content=_wrap_paragraphs([
                    summary,
                    "专家指出，项目落地需要结合地方产业基础，配套完善的人才、资金与安全保障机制。",
                    "重安网络安全与人工智能科普平台将持续跟踪前沿政策与技术成果，协助伙伴单位制定行动计划。",
                ]),
                cover_image=f"https://picsum.photos/seed/frontier{idx}/960/420",
                reference_link="https://www.kepuchina.cn",
                published_on=base_date - timedelta(days=idx + 2),
            )
        )
    db.session.bulk_save_objects(frontiers)


def _seed_videos():
    base_date = date.today()
    video_data = [
        ("Bilibili", "网络安全宣传周高校直播课堂", "https://www.bilibili.com", "45:20"),
        ("科普中国", "AI 赋能产业数字化案例分享", "https://www.kepuchina.cn", "18:45"),
        ("人民网科普", "数据安全治理三步走", "https://science.people.com.cn", "22:10"),
        ("Bilibili", "攻防演练蓝队经验交流", "https://www.bilibili.com", "33:15"),
        ("科普中国", "智慧校园建设专题讲座", "https://www.kepuchina.cn", "26:05"),
        ("人民网科普", "算力网络新基建观察", "https://science.people.com.cn", "19:12"),
        ("Bilibili", "AI 大模型安全测试方法", "https://www.bilibili.com", "28:36"),
        ("科普中国", "工业互联网安全实战案例", "https://www.kepuchina.cn", "31:54"),
    ]

    videos = []
    for idx, (platform, title, url, duration) in enumerate(video_data, start=1):
        videos.append(
            Video(
                title=title,
                platform=platform,
                url=url,
                description="围绕网络安全与人工智能融合主题的课程，提供在线观看入口。",
                cover_image=f"https://picsum.photos/seed/video{idx}/640/360",
                duration=duration,
                published_on=base_date - timedelta(days=idx + 1),
            )
        )
    db.session.bulk_save_objects(videos)


def _seed_ai_apps():
    apps = [
        ("讯飞星火", "通用大模型", "面向教育、政务、企业提供多语种对话与知识问答能力。", "https://xinghuo.xfyun.cn", "https://via.placeholder.com/40x40/FF6B6B/FFFFFF?text=讯飞"),
        ("文心一言", "通用大模型", "百度推出的知识增强大模型，适合内容创作与企业知识库问答。", "https://yiyan.baidu.com", "https://via.placeholder.com/40x40/4ECDC4/FFFFFF?text=文心"),
        ("华为盘古", "行业大模型", "覆盖政府、金融、制造等行业的专属模型与开发工具。", "https://www.huaweicloud.com/pangu", "https://via.placeholder.com/40x40/45B7D1/FFFFFF?text=盘古"),
        ("360 安全大模型", "安全大模型", "聚焦漏洞分析、攻防推演、安全运营辅助决策。", "https://ai.360.cn", "https://via.placeholder.com/40x40/F39C12/FFFFFF?text=360"),
        ("通义千问", "通用大模型", "阿里云推出的多模态大模型，提供企业服务接口。", "https://tongyi.aliyun.com", "https://via.placeholder.com/40x40/E74C3C/FFFFFF?text=通义"),
        ("飞桨 PaddlePaddle", "开源框架", "国产开源深度学习平台，适合教学与科研。", "https://www.paddlepaddle.org.cn", "https://via.placeholder.com/40x40/9B59B6/FFFFFF?text=飞桨"),
        ("MindSpore", "开源框架", "华为开源的全场景 AI 计算框架，支持端边云协同。", "https://www.mindspore.cn", "https://via.placeholder.com/40x40/16A085/FFFFFF?text=思源"),
        ("旷视天元", "行业平台", "提供视觉智能解决方案，覆盖城市管理与工业质检。", "https://www.megvii.com", "https://via.placeholder.com/40x40/D35400/FFFFFF?text=旷视"),
        ("商汤日日新", "行业平台", "提供智慧教育、智能制造等多场景 AI 服务。", "https://www.sensetime.com/cn", "https://via.placeholder.com/40x40/C0392B/FFFFFF?text=商汤"),
        ("腾讯混元", "通用大模型", "支持企业定制知识库问答、智能客服等应用。", "https://hunyuan.tencent.com", "https://via.placeholder.com/40x40/27AE60/FFFFFF?text=腾讯"),
        ("百度飞桨工业智脑", "行业平台", "面向制造业的智能诊断与预测维护方案。", "https://www.paddlepaddle.org.cn", ""),
        ("科大讯飞开放平台", "开发平台", "提供语音识别、机器翻译、OCR 等能力接口。", "https://www.xfyun.cn", ""),
    ]

    db.session.bulk_save_objects(
        [
            AIApplication(
                name=name,
                category=category,
                description=description,
                website=website,
                logo=logo,
            )
            for name, category, description, website, logo in apps
        ]
    )


def _seed_comments():
    base_date = datetime.now()
    items = [
        ("刘老师", "重庆市", "信息中心", "非常实用的巡检表，准备在学院内部推广。", "article", 1),
        ("王同学", "成都", "学生", "希望后续能提供更多实训账号申请渠道。", "article", 2),
        ("张工", "万州", "运维工程师", "AI 态势平台的案例很接地气，值得参考。", "article", 2),
        ("赵老师", "达州", "教师", "数据分类分级模板正好解决当前痛点。", "article", 3),
        ("陈经理", "重庆", "企业服务", "期待更多工业互联网安全内容。", "article", 6),
        ("黄老师", "涪陵", "教师", "宣传周活动策划细致，已收藏。", "article", 9),
        ("李同学", "南川", "学生", "视频课讲解很清晰，对实训帮助大。", "video", 1),
        ("周老师", "遂宁", "教研员", "对抗演练的经验值得借鉴。", "video", 4),
        ("杨工", "江北", "安全顾问", "金融行业零信任案例分析到位。", "frontier", 10),
        ("吴老师", "渝北", "班主任", "AI 助教试点经验值得学习。", "frontier", 3),
        ("周先生", "江津", "企业负责人", "工业大模型内容很有启发。", "frontier", 2),
        ("邓女士", "大足", "运维", "算力调度示例里的节能手段不错。", "frontier", 1),
        ("冯同学", "北碚", "学生", "AI 安全测试工具收藏了。", "article", 12),
        ("罗老师", "忠县", "辅导员", "高校 AI 实验室经验总结很实用。", "article", 11),
        ("孙工程师", "重庆", "系统工程师", "政务云加固要点很实操。", "article", 5),
        ("郭同学", "潼南", "学生", "希望开放更多题库资源。", "video", 2),
        ("李老师", "梁平", "教师", "互动社区内容挺丰富。", "article", 4),
        ("潘同学", "合川", "学生", "感谢分享的 AI 工具清单。", "article", 8),
        ("向老师", "永川", "教务", "安全治理清单可直接应用。", "article", 10),
        ("陈博士", "高新区", "研究员", "量子安全通信内容值得跟进。", "frontier", 12),
        ("杨女士", "璧山", "企业 HR", "希望参与联盟活动。", "article", 1),
        ("周工", "江北", "架构师", "国产数据库替换建议很有参考价值。", "frontier", 8),
        ("蒋同学", "万盛", "学生", "视频配图很好，希望有字幕版本。", "video", 3),
        ("贺老师", "铜梁", "教师", "数据备份方案写得很详细。", "article", 8),
    ]

    comments = []
    for idx, (author, city, occupation, body, source_type, source_id) in enumerate(items):
        comments.append(
            Comment(
                author=author,
                city=city,
                occupation=occupation,
                body=body,
                source_type=source_type,
                source_id=source_id,
                created_at=base_date - timedelta(hours=idx * 4),
            )
        )
    db.session.bulk_save_objects(comments)


def _seed_qas():
    qas = [
        CommunityQA(
            question="如何申请体验实训平台？",
            answer="发送单位介绍及联系人信息至 cooperate@cq-sec-ai.cn，工作人员会提供账号和使用指南。",
            category="实训",
        ),
        CommunityQA(
            question="是否支持线下安全培训？",
            answer="中心可根据单位需求安排专家授课与实操演练，欢迎提前一个月预约。",
            category="培训",
        ),
        CommunityQA(
            question="学生能否参与联盟活动？",
            answer="欢迎大中专学生以团队形式报名，可获得导师辅导和项目实践机会。",
            category="活动",
        ),
        CommunityQA(
            question="合作内容有哪些？",
            answer="包括课程共建、案例共享、技术咨询、实训平台共建等，具体可面对面沟通。",
            category="合作",
        ),
    ]
    db.session.bulk_save_objects(qas)


def _seed_stats():
    stats = [
        SiteStat(metric="科普文章", value=32, description="平台发布的科普文章数量。"),
        SiteStat(metric="前沿动态", value=18, description="最新科技前沿资讯数量。"),
        SiteStat(metric="视频资源", value=25, description="精选视频资源总量。"),
        SiteStat(metric="访问人次", value=420, description="累计访问人次达到 420+。"),
    ]
    db.session.bulk_save_objects(stats)


def _seed_partners():
    partners = [
        Partner(name="重庆安全技术职业学院", contact="联合建设网络安全实训中心"),
        Partner(name="三六零数字安全科技集团有限公司", contact="提供安全攻防技术支持"),
        Partner(name="重庆市万州区大数据应用发展管理局", contact="统筹区域数字化转型项目"),
        Partner(name="重庆市江北区教育委员会", contact="共建校园安全示范项目"),
    ]
    db.session.bulk_save_objects(partners)


def _seed_users():
    base_datetime = datetime.now()
    users = [
        User(name="谭劲松", organization="重安网络安全与人工智能科普平台", email="tanjingsong@cq-sec-ai.cn", phone="13900001111", role="主任", joined_at=base_datetime - timedelta(days=120)),
        User(name="李明", organization="重安网络安全与人工智能科普平台", email="liming@cq-sec-ai.cn", phone="13600002222", role="副主任", joined_at=base_datetime - timedelta(days=110)),
        User(name="王珊", organization="重安网络安全与人工智能科普平台", email="wangshan@cq-sec-ai.cn", phone="13800003333", role="副主任", joined_at=base_datetime - timedelta(days=90)),
        User(name="耿贵宁", organization="技术委员会", email="genggn@cq-sec-ai.cn", phone="13700004444", role="技术委员会主任", joined_at=base_datetime - timedelta(days=80)),
        User(name="陈浩", organization="重庆安全技术职业学院", email="chenhao@cqsafe.edu.cn", phone="15012345678", role="专家顾问", joined_at=base_datetime - timedelta(days=70)),
        User(name="赵蕾", organization="三六零数字安全", email="zhaolei@360.cn", phone="15187654321", role="企业导师", joined_at=base_datetime - timedelta(days=60)),
        User(name="周建", organization="重庆市万州区大数据局", email="zhoujian@wanzhou.gov.cn", phone="15276543210", role="项目负责人", joined_at=base_datetime - timedelta(days=50)),
        User(name="刘婷", organization="重庆某中学", email="liuting@school.cn", phone="13612349876", role="教师", joined_at=base_datetime - timedelta(days=40)),
        User(name="杨杰", organization="重庆工业企业", email="yangjie@industry.cn", phone="13598765432", role="企业工程师", joined_at=base_datetime - timedelta(days=35)),
        User(name="何涛", organization="万州职业学院", email="hetao@vocedu.cn", phone="13487651234", role="教师", joined_at=base_datetime - timedelta(days=30)),
    ]
    db.session.bulk_save_objects(users)


def _seed_admin():
    admin = AdminUser.query.filter_by(username="admin").first()
    if not admin:
        admin = AdminUser(username="admin")
    admin.set_password("admin123")
    db.session.add(admin)


def _wrap_paragraphs(paragraphs):
    return "".join(f"<p>{p}</p>" for p in paragraphs)
