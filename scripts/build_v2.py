from pathlib import Path
import model_comparison as mc
from search_landing import PATHS as SEARCH_PATHS, EDITED, LABELS as SEARCH_LABELS, resource_links, related, brand_intro, collection_schema, guide_content, landing, write_sitemap
import re,json,html,shutil,csv,io,sys
from datetime import date
from urllib.parse import quote_plus
from enrich_inventory import enrich_all
from shop_catalog_links import catalog_link, model_links
from photo_audit import build_photo_audit
from seo_content import MARKETS, MARKET_COPY, MARKET_DETAILS, GUIDES, CATEGORY_NAMES, UI as SEO_UI
from company_profile import ADDRESS, BUYER_PATH, buyer_link, buyer_content, metadata, organization, organization_script, SHORT_GUIDE_TITLES
import telegram_block as _tg

R=Path(__file__).resolve().parents[1]; DATA=R/'data/vehicles.json'; BASE='https://jinbacars.com';INDEXNOW_KEY='6d9a7c2e4f8b41a39c5d7e0b2f6a8c14'
langs=['en','zh','ru','ar']
T={
'en':dict(home='Home',inventory='Inventory',about='About',process='How it works',services='Services',company='Company',contact='Contact',quote='Get a quote',hero='China used cars, ready for the world.',hero2='Choose verified inventory and coordinate export documents and shipping with one dedicated team.',browse='Browse vehicles',advisor='Talk to an advisor',stock='Verified inventory',popular='Vehicles ready for export',all='View all vehicles',steps='From shortlist to shipment',step1='Share your requirement',step2='Receive a shortlist',step3='Review vehicle details',step4='Confirm quotation',step5='Documents and customs',step6='Ship to your port',cta='Tell us which vehicle you need.',ctap='Send the model, budget and destination port for a quotation.',whatsapp='Start on WhatsApp',year='Year',mileage='Mileage',fuel='Fuel',trans='Transmission',brand='Brand',model='Model',photos='available photos',onephoto='available photo',details='Details',search='Search model, brand or stock no. (e.g. JB-11940)',anyprice='Any price',filter='Filter',anybrand='All brands',anyfuel='All fuels',anyyear='All years',back='Back to inventory',condition='Vehicle information',desc='Contact us for the current condition report, inspection details and export quotation.',limited='Only the photos currently available are shown. Add the original exterior and interior set before treating the gallery as complete.',email='Email',location='Xinyu, Jiangxi, China',rights='All rights reserved.'),
'zh':dict(home='首页',inventory='车辆库存',about='关于我们',process='采购流程',services='出口服务',company='公司介绍',contact='联系我们',quote='获取报价',hero='中国优质二手车，驶向全球。',hero2='精选真实车源，由专属团队协调出口文件、报关和国际运输。',browse='浏览车辆',advisor='咨询出口顾问',stock='真实车辆库存',popular='适合出口的精选车辆',all='查看全部车辆',steps='从选车到发运，全程服务',step1='告诉我们需求',step2='获取推荐清单',step3='查看车辆资料',step4='确认报价',step5='出口文件与报关',step6='发运至目的港',cta='告诉我们你需要什么车。',ctap='发送车型、预算和目的港，我们为你准备报价。',whatsapp='WhatsApp咨询',year='年份',mileage='里程',fuel='燃料',trans='变速箱',brand='品牌',model='车型',photos='张现有照片',onephoto='张现有照片',details='查看详情',search='搜车型/品牌/库存编号（如 JB-11940）',anyprice='全部价格',filter='筛选',anybrand='全部品牌',anyfuel='全部燃料',anyyear='全部年份',back='返回车辆列表',condition='车辆信息',desc='联系我们获取当前车况报告、检测详情和出口报价。',limited='这里只展示当前已有的照片，补齐同一台车的外观和内饰原图后才标记为完整图集。',email='邮箱',location='中国江西省新余市',rights='版权所有。'),
'ru':dict(home='Главная',inventory='Автомобили',about='О компании',process='Как это работает',services='Услуги',company='Компания',contact='Контакты',quote='Получить цену',hero='Автомобили из Китая — для всего мира.',hero2='Проверенный ассортимент, экспортные документы и доставка с одной командой.',browse='Смотреть автомобили',advisor='Связаться с консультантом',stock='Проверенный ассортимент',popular='Автомобили для экспорта',all='Все автомобили',steps='От выбора до отправки',step1='Сообщите требования',step2='Получите подборку',step3='Проверьте данные авто',step4='Подтвердите цену',step5='Документы и таможня',step6='Доставка в ваш порт',cta='Скажите, какой автомобиль вам нужен.',ctap='Отправьте модель, бюджет и порт назначения.',whatsapp='Написать в WhatsApp',year='Год',mileage='Пробег',fuel='Топливо',trans='Коробка',brand='Марка',model='Модель',photos='доступных фото',onephoto='доступное фото',details='Подробнее',search='Модель, марка или номер (напр. JB-11940)',anyprice='Любая цена',filter='Фильтр',anybrand='Все марки',anyfuel='Все виды топлива',anyyear='Все годы',back='Назад к списку',condition='Информация об автомобиле',desc='Свяжитесь с нами для получения отчета о состоянии, осмотра и экспортного предложения.',limited='Показаны только доступные фотографии. Галерея считается полной после загрузки оригинальных фото именно этого автомобиля.',email='Email',location='Синьюй, Цзянси, Китай',rights='Все права защищены.'),
'ar':dict(home='الرئيسية',inventory='السيارات',about='من نحن',process='آلية العمل',services='الخدمات',company='الشركة',contact='اتصل بنا',quote='احصل على عرض',hero='سيارات الصين المستعملة جاهزة للعالم.',hero2='مخزون موثّق ووثائق تصدير وشحن عبر فريق واحد.',browse='تصفح السيارات',advisor='تحدث مع مستشار',stock='مخزون موثّق',popular='سيارات جاهزة للتصدير',all='كل السيارات',steps='من الاختيار إلى الشحن',step1='شارك متطلباتك',step2='استلم قائمة مختارة',step3='راجع بيانات السيارة',step4='أكد العرض',step5='الوثائق والجمارك',step6='الشحن إلى مينائك',cta='أخبرنا بالسيارة التي تحتاجها.',ctap='أرسل الطراز والميزانية وميناء الوصول.',whatsapp='ابدأ عبر واتساب',year='السنة',mileage='الممشى',fuel='الوقود',trans='ناقل الحركة',brand='العلامة',model='الطراز',photos='صور متاحة',onephoto='صورة متاحة',details='التفاصيل',search='ابحث بالطراز أو العلامة أو رقم المخزون (مثال JB-11940)',anyprice='كل الأسعار',filter='تصفية',anybrand='كل العلامات',anyfuel='كل أنواع الوقود',anyyear='كل السنوات',back='العودة للمخزون',condition='معلومات السيارة',desc='تواصل معنا للحصول على تقرير الحالة وتفاصيل الفحص وعرض التصدير.',limited='نعرض الصور المتاحة فقط، وتكتمل المجموعة بعد رفع صور أصلية خارجية وداخلية للسيارة نفسها.',email='البريد الإلكتروني',location='شينيو، جيانغشي، الصين',rights='جميع الحقوق محفوظة.')}

for _lang,_safe in {
 'en':dict(inventory='Vehicle listings',stock='Listings to verify',popular='Browse selected listings',hero2='Browse vehicle listings from China and reconfirm availability, condition and export terms before purchase.'),
 'zh':dict(inventory='车辆信息',stock='待核验车源',popular='浏览部分车辆信息',hero2='浏览中国来源车辆信息，采购前逐车确认可售情况、车况和出口条款。'),
 'ru':dict(inventory='Объявления об авто',stock='Объявления для проверки',popular='Выбранные объявления',hero2='Смотрите объявления из Китая и уточняйте наличие, состояние и экспортные условия до покупки.'),
 'ar':dict(inventory='قوائم السيارات',stock='قوائم للتحقق',popular='تصفح قوائم مختارة',hero2='تصفح قوائم السيارات من الصين وتأكد من التوافر والحالة وشروط التصدير قبل الشراء.')
}.items(): T[_lang].update(_safe)
for _lang in langs:
 T[_lang]['location']=ADDRESS[_lang]
T['en']['inventory']='Used cars from China'
T['zh']['inventory']='中国二手车车源'

L={
'en':dict(privacy='Privacy Policy',terms='Terms of Service',form='Request an export quotation',name='Name',country='Country / region',port='Destination port',vehicle='Vehicle / model',budget='Budget (USD)',message='Requirements',send='Send inquiry',required='Required fields',price='Prices are indicative in USD and exclude freight, customs duties, taxes and destination charges unless a written quotation states otherwise.',availability='Vehicle availability, specifications, mileage and condition must be reconfirmed before payment.',privacy_intro='We collect only the information you submit so we can answer your inquiry and prepare an export quotation.',privacy_body='Inquiry details may include your name, email, country, destination port, vehicle preference, budget and message. We use them for customer communication, quotation preparation, shipping coordination and legal compliance. We do not sell personal information. Service providers may process information only where needed to operate communications, hosting or shipping. Contact us to request access, correction or deletion.',terms_intro='These terms explain the basis for vehicle information, quotations and export services shown on this website.',terms_body='Website inventory is informational and is not a binding offer. Availability, price, specifications, mileage, condition and photo coverage must be reconfirmed in a written quotation and vehicle condition report. Prices exclude freight, insurance, customs duties, taxes, registration and destination charges unless explicitly included. A transaction begins only after both parties accept written commercial terms. Buyers are responsible for confirming import eligibility in the destination country.'),
'zh':dict(privacy='隐私政策',terms='服务条款',form='申请出口报价',name='姓名',country='国家／地区',port='目的港',vehicle='车辆／车型',budget='预算（美元）',message='具体需求',send='提交询盘',required='必填项目',price='页面价格为美元参考价；除非书面报价明确说明，否则不含海运费、关税、税费及目的地费用。',availability='车辆库存、配置、里程和车况须在付款前重新确认。',privacy_intro='我们仅收集你主动提交的信息，用于回复询盘和准备出口报价。',privacy_body='询盘可能包含姓名、邮箱、国家、目的港、意向车型、预算和留言。我们仅将其用于客户沟通、报价、运输协调和合规，不出售个人信息。通信、托管或运输服务商仅可在提供服务所需范围内处理信息。你可以联系我们申请查阅、更正或删除信息。',terms_intro='本条款说明网站车辆信息、报价和出口服务的基本规则。',terms_body='网站库存仅供参考，不构成有约束力的销售要约。库存、价格、配置、里程、车况和照片数量须以书面报价及车况报告重新确认为准。除非明确列入，价格不含运费、保险、关税、税费、注册及目的地费用。双方接受书面商务条款后交易方可成立。买方负责确认车辆是否符合目的国进口要求。'),
'ru':dict(privacy='Политика конфиденциальности',terms='Условия обслуживания',form='Запросить экспортное предложение',name='Имя',country='Страна / регион',port='Порт назначения',vehicle='Автомобиль / модель',budget='Бюджет (USD)',message='Требования',send='Отправить запрос',required='Обязательные поля',price='Цены указаны ориентировочно в USD и не включают фрахт, пошлины, налоги и расходы в стране назначения, если иное не указано в письменном предложении.',availability='Наличие, характеристики, пробег и состояние автомобиля подтверждаются до оплаты.',privacy_intro='Мы собираем только отправленные вами данные, чтобы ответить на запрос и подготовить экспортное предложение.',privacy_body='Запрос может содержать имя, email, страну, порт назначения, предпочтения, бюджет и сообщение. Данные используются для связи, подготовки предложения, координации доставки и соблюдения закона. Мы не продаём персональные данные. Поставщики услуг обрабатывают их только для связи, хостинга или перевозки. Вы можете запросить доступ, исправление или удаление.',terms_intro='Эти условия определяют основу информации об автомобилях, предложений и экспортных услуг сайта.',terms_body='Инвентарь на сайте носит информационный характер и не является обязательной офертой. Наличие, цена, характеристики, пробег, состояние и фотографии подтверждаются письменным предложением и отчётом. Если не указано иное, цена не включает фрахт, страхование, пошлины, налоги, регистрацию и расходы назначения. Сделка начинается после принятия письменных условий обеими сторонами. Покупатель проверяет правила импорта своей страны.'),
'ar':dict(privacy='سياسة الخصوصية',terms='شروط الخدمة',form='طلب عرض تصدير',name='الاسم',country='الدولة / المنطقة',port='ميناء الوصول',vehicle='السيارة / الطراز',budget='الميزانية (دولار)',message='المتطلبات',send='إرسال الاستفسار',required='حقول مطلوبة',price='الأسعار استرشادية بالدولار ولا تشمل الشحن أو الجمارك أو الضرائب أو رسوم الوجهة ما لم ينص عرض مكتوب على غير ذلك.',availability='يجب إعادة تأكيد التوفر والمواصفات والمسافة والحالة قبل الدفع.',privacy_intro='نجمع فقط المعلومات التي ترسلها للرد على استفسارك وإعداد عرض التصدير.',privacy_body='قد تتضمن بيانات الاستفسار الاسم والبريد والدولة وميناء الوصول والطراز والميزانية والرسالة. نستخدمها للتواصل وإعداد العرض وتنسيق الشحن والامتثال القانوني، ولا نبيع البيانات الشخصية. لا يعالج مقدمو الخدمات البيانات إلا لتشغيل الاتصالات أو الاستضافة أو الشحن. يمكنك طلب الوصول أو التصحيح أو الحذف.',terms_intro='توضح هذه الشروط أساس معلومات السيارات والعروض وخدمات التصدير على الموقع.',terms_body='المخزون المعروض للمعلومات فقط ولا يمثل عرض بيع ملزماً. يجب تأكيد التوفر والسعر والمواصفات والمسافة والحالة والصور في عرض مكتوب وتقرير حالة. لا يشمل السعر الشحن أو التأمين أو الجمارك أو الضرائب أو التسجيل ورسوم الوجهة ما لم تُذكر صراحة. تبدأ المعاملة بعد قبول الطرفين للشروط المكتوبة. ويتحمل المشتري مسؤولية التحقق من أهلية الاستيراد في بلده.')}

E={
'en':dict(stock_id='Stock ID',body_type='Body type',engine='Engine / motor',drive='Drive',color='Color',seats='Seats',production_date='Production',registration_date='First registration',vin_last6='VIN last 6',emission='Emission',departure_port='Departure port',trade_term='Trade term',complete='Complete original photo set',limited='Limited photo set',admin='Inventory admin'),
'zh':dict(stock_id='库存编号',body_type='车身类型',engine='发动机／电机',drive='驱动方式',color='颜色',seats='座位数',production_date='生产日期',registration_date='首次上牌',vin_last6='VIN后6位',emission='排放标准',departure_port='发运港',trade_term='贸易条款',complete='完整原始照片',limited='照片待补充',admin='车辆管理后台'),
'ru':dict(stock_id='Номер',body_type='Кузов',engine='Двигатель / мотор',drive='Привод',color='Цвет',seats='Места',production_date='Производство',registration_date='Первая регистрация',vin_last6='Последние 6 VIN',emission='Экостандарт',departure_port='Порт отправления',trade_term='Условия поставки',complete='Полный комплект оригинальных фото',limited='Ограниченный комплект фото',admin='Управление складом'),
'ar':dict(stock_id='رقم المخزون',body_type='نوع الهيكل',engine='المحرك',drive='نظام الدفع',color='اللون',seats='المقاعد',production_date='تاريخ الإنتاج',registration_date='أول تسجيل',vin_last6='آخر 6 من VIN',emission='معيار الانبعاث',departure_port='ميناء المغادرة',trade_term='شرط التجارة',complete='مجموعة صور أصلية كاملة',limited='صور محدودة',admin='إدارة المخزون')}

def clean(x): return re.sub('<[^>]+>','',x).strip()
def extract():
 photos=json.loads((R/'assets/vehicle-images.json').read_text())
 out=[]
 for i in range(1,161):
  p=R/f'cars/{i}/index.html'; s=p.read_text(errors='ignore')
  block=(re.search(r'<div class="detail-info">([\s\S]*?)<div class="detail-cta">',s) or [None,s])[1]
  title=clean((re.search(r'<h1>(.*?)</h1>',block) or [None,f'Vehicle {i}'])[1])
  price=clean((re.search(r'<div class="price">(.*?)</div>',block) or [None,'Ask price'])[1]).replace('USD','').strip()
  specs={clean(a):clean(b) for a,b in re.findall(r'<div class="label">(.*?)</div><div class="value">(.*?)</div>',block)}
  out.append(dict(id=i,title=title,price=price,year=specs.get('年份',''),mileage=specs.get('里程',''),fuel=specs.get('燃料',''),transmission=specs.get('变速箱',''),brand=specs.get('品牌',''),model=specs.get('车型',title),photos=photos.get(str(i),[])))
 return out

def esc(x):return html.escape(str(x),quote=True)
def alt(lang,path='/'):
 return ''.join(f'<a class="{"active" if l==lang else ""}" href="/{l}{path}">{l.upper() if l!="zh" else "中文"}</a>' for l in langs)
# SEO-optimized title templates
SEO_TITLES = {
    'en': {'home': 'China Used Car Export | Verified Inventory for Global Shipping - Jinba Auto', 'inventory': 'Used Cars for Export from China | Browse 150+ Verified Vehicles', 'about': 'About Us | China Used Car Export Company', 'contact': 'Contact Us | Get a Quote for Used Car Export from China'},
    'zh': {'home': '中国二手车出口 | 真实库存全球运输 - 金霸汽车', 'inventory': '中国二手车出口库存 | 浏览150+经验证车辆', 'about': '关于我们 | 中国二手车出口公司', 'contact': '联系我们 | 获取中国二手车出口报价'},
    'ru': {'home': 'Экспорт подержанных авто из Китая | Проверенный ассортимент', 'inventory': 'Подержанные автомобили на экспорт из Китая | 150+ авто', 'about': 'О компании | Экспорт авто из Китая', 'contact': 'Связаться с нами | Запросить цену на экспорт авто из Китая'},
    'ar': {'home': 'تصدير سيارات مستعملة من الصين | مخزون موثّق', 'inventory': 'سيارات مستعملة للتصدير من الصين | 150+ سيارة', 'about': 'من نحن | شركة تصدير سيارات من الصين', 'contact': 'اتصل بنا | اطلب عرض سعر لتصدير سيارات من الصين'},
}

# Contact-form copy is kept separate from the vehicle inventory translations.
CONTACT_EXTRA={
 'en':dict(interest='What are you looking for?',choose='Select one',used='Used vehicles',parts='Legally reusable dismantled parts',item='Vehicle model / part requested',phone='WhatsApp number (optional, with country code)',optin='I agree that JINBA CARS may message this number on WhatsApp about my inquiry and relevant used-vehicle or lawful reusable-parts availability. I can withdraw consent at any time by replying STOP.',note='Availability and legal export eligibility are checked before any quotation.',channel='Follow our WhatsApp Channel',channel_note='See vehicle updates and export information; following does not subscribe you to private messages.',privacy_wa='WhatsApp contact is optional. We message your number only if you provide it and separately check the WhatsApp consent box, or you start a WhatsApp conversation with us. Consent covers your inquiry and relevant availability updates; reply STOP to withdraw it. The inquiry form is processed by Formspree.'),
 'zh':dict(interest='采购需求',choose='请选择',used='二手整车',parts='合法可再利用的拆解件',item='车型／配件需求',phone='WhatsApp 号码（选填，请带国家区号）',optin='我同意 JINBA CARS 通过 WhatsApp 向此号码发送与本次询盘及相关二手车或合法可再利用配件供应有关的信息。我可随时回复 STOP 撤回同意。',note='我们将在报价前核实供应情况及合法出口资格。',channel='关注 WhatsApp 频道',channel_note='获取车源和出口知识；关注频道不会订阅私人消息。',privacy_wa='WhatsApp 联系方式为选填。只有在您提供号码并单独勾选 WhatsApp 同意框，或主动向我们发起 WhatsApp 对话时，我们才会向该号码发送消息。同意范围包括本次询盘和相关供应更新；回复 STOP 可撤回。询盘表单由 Formspree 处理。'),
 'ru':dict(interest='Что вы ищете?',choose='Выберите',used='Подержанные автомобили',parts='Законно пригодные к повторному использованию демонтированные запчасти',item='Модель / нужная деталь',phone='Номер WhatsApp (необязательно, с кодом страны)',optin='Я согласен получать от JINBA CARS сообщения в WhatsApp по моему запросу и о наличии подходящих подержанных автомобилей или законно пригодных деталей. Я могу отозвать согласие в любое время, ответив STOP.',note='Наличие и законность экспорта проверяются до предложения.',channel='Подписаться на канал WhatsApp',channel_note='Обновления автомобилей и информация об экспорте; подписка не включает личные сообщения.',privacy_wa='Номер WhatsApp указывать необязательно. Мы пишем вам в WhatsApp только если вы указали номер и отдельно отметили согласие либо сами начали переписку с нами. Согласие относится к запросу и обновлениям о подходящих предложениях; ответьте STOP, чтобы отозвать его. Форма обрабатывается сервисом Formspree.'),
 'ar':dict(interest='ماذا تبحث عنه؟',choose='اختر',used='سيارات مستعملة',parts='قطع مفككة قابلة لإعادة الاستخدام بشكل قانوني',item='الطراز / القطعة المطلوبة',phone='رقم واتساب (اختياري، مع رمز الدولة)',optin='أوافق على أن ترسل JINBA CARS رسائل واتساب إلى هذا الرقم بشأن طلبي وتوافر السيارات المستعملة أو القطع القابلة لإعادة الاستخدام بشكل قانوني. يمكنني سحب موافقتي في أي وقت بالرد STOP.',note='يُتحقق من التوافر وأهلية التصدير القانونية قبل تقديم أي عرض.',channel='تابع قناة واتساب',channel_note='تحديثات السيارات ومعلومات التصدير؛ متابعة القناة لا تعني الاشتراك في رسائل خاصة.',privacy_wa='رقم واتساب اختياري. لا نراسلك عبر واتساب إلا إذا قدمت الرقم ووافقت بشكل منفصل، أو بدأت أنت محادثة معنا. تشمل الموافقة طلبك وتحديثات التوافر ذات الصلة؛ يمكنك سحبها بالرد STOP. تعالج Formspree نموذج الاستفسار.'),
}
for _lang,_company,_quantity in (
 ('en','Company name (optional)','Expected monthly quantity (vehicles or parts)'),
 ('zh','公司名称（选填）','预计每月采购量（车辆或配件件数）'),
 ('ru','Название компании (необязательно)','Планируемое количество в месяц (авто или деталей)'),
 ('ar','اسم الشركة (اختياري)','الكمية المتوقعة شهرياً (سيارات أو قطع)'),
):
 CONTACT_EXTRA[_lang].update(company=_company,quantity=_quantity)
CONTACT_EXTRA['en'].update(privacy_wa='This page prepares your inquiry in your browser. It opens WhatsApp or your email app; you must press Send there to deliver it. We may reply to your inquiry on WhatsApp when you start the conversation. Availability updates require your separate consent; reply STOP to withdraw it.', prepare='Prepare your inquiry', send_wa='Continue on WhatsApp', send_email='Continue by email', open_note='Your message is ready. Complete the final Send step in WhatsApp or your email app.', no_js='If these buttons do not work, use the WhatsApp or email links on this page.')
CONTACT_EXTRA['zh'].update(privacy_wa='此页面仅在您的浏览器中整理询盘，然后打开 WhatsApp 或邮件应用；您需要在该应用内点击发送才能送达。您主动开启 WhatsApp 对话后，我们可回复本次询盘。后续供应信息须另行同意；回复 STOP 可撤回。', prepare='填写采购需求', send_wa='转到 WhatsApp', send_email='转到邮箱', open_note='消息已准备好。请在 WhatsApp 或邮件应用中点击发送。', no_js='若按钮无法使用，请点击本页的 WhatsApp 或邮箱链接。')
CONTACT_EXTRA['ru'].update(privacy_wa='Эта страница составляет запрос в вашем браузере и открывает WhatsApp или почтовое приложение. Чтобы доставить запрос, нажмите «Отправить» там. Мы можем ответить на начатый вами чат WhatsApp; обновления о наличии требуют отдельного согласия. Ответьте STOP, чтобы отозвать его.', prepare='Подготовить запрос', send_wa='Продолжить в WhatsApp', send_email='Продолжить по email', open_note='Сообщение подготовлено. Нажмите «Отправить» в WhatsApp или почтовом приложении.', no_js='Если кнопки не работают, воспользуйтесь ссылками WhatsApp или email на этой странице.')
CONTACT_EXTRA['ar'].update(privacy_wa='تُعد هذه الصفحة طلبك داخل المتصفح ثم تفتح واتساب أو تطبيق البريد. يجب الضغط على إرسال هناك حتى يصل الطلب. يمكننا الرد على محادثة واتساب التي تبدأها؛ وتتطلب تحديثات التوافر موافقة منفصلة. يمكنك سحبها بالرد STOP.', prepare='إعداد الطلب', send_wa='المتابعة عبر واتساب', send_email='المتابعة بالبريد', open_note='الرسالة جاهزة. اضغط إرسال في واتساب أو تطبيق البريد لإيصالها.', no_js='إذا لم تعمل الأزرار، استخدم رابط واتساب أو البريد في هذه الصفحة.')
PRIVACY_EXTRA={
 'en':'You may also submit a company name, expected monthly quantity and WhatsApp number.',
 'zh':'您也可以提交公司名称、预计每月采购量和 WhatsApp 号码。',
 'ru':'Вы также можете указать компанию, планируемое количество в месяц и номер WhatsApp.',
 'ar':'يمكنك أيضاً تقديم اسم الشركة والكمية الشهرية المتوقعة ورقم واتساب.',
}

def head(lang,title,desc,canonical,image='/images/og-image.jpg',page_type='website',extra_schema='',crumbs=None):
 global _PENDING_CRUMB_LD
 title,desc=metadata(lang,canonical,title,desc)
 if canonical in ('/', '/about/', '/contact/'):
  extra_schema += organization_script()
 if len(title)>95:title=title[:92].rstrip()+'...'
 if len(desc)>160:desc=desc[:157].rstrip()+'...'
 # Auto-generate SEO title for home page
 if canonical == '/' and '|' not in title:
  title = SEO_TITLES.get(lang, SEO_TITLES['en']).get('home', title)
 # 2026-10-08：把 breadcrumbs() 暂存的面包屑 ld+json 读进 <head>
 _crumb = breadcrumb_ld(crumbs) if crumbs else _PENDING_CRUMB_LD
 _PENDING_CRUMB_LD = ''
 extra_schema = _crumb + extra_schema
 hre=''.join(f'<link rel="alternate" hreflang="{l}" href="{BASE}/{l}{canonical}">' for l in langs)+f'<link rel="alternate" hreflang="x-default" href="{BASE}/en{canonical}">'
 image_url=image if image.startswith('http') else BASE+image
 og_locale={'en':'en_US','zh':'zh_CN','ru':'ru_RU','ar':'ar_AR'}[lang]
 return f'''<!doctype html><html lang="{lang if lang!='zh' else 'zh-CN'}" dir="{'rtl' if lang=='ar' else 'ltr'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#071827"><meta name="google-site-verification" content="hpe_PNYRQogsN199OCEqggbxRhlvZKMk3oylavUxvK0"><meta name="yandex-verification" content="d349dc679919fbc6"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"><meta property="og:site_name" content="JINBA CARS"><meta property="og:locale" content="{og_locale}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="{page_type}"><meta property="og:url" content="{BASE}/{lang}{canonical}"><meta property="og:image" content="{esc(image_url)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{esc(image_url)}"><link rel="canonical" href="{BASE}/{lang}{canonical}">{hre}<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="alternate" type="application/rss+xml" title="Jinba Auto Export Inventory" href="/feed.xml"><link rel="preconnect" href="https://www.googletagmanager.com"><link rel="preconnect" href="https://wa.me"><link rel="stylesheet" href="/assets/design-system.css"><link rel="stylesheet" href="/assets/jinba-v8.css?v=20261008"><link rel="stylesheet" href="/assets/telegram.css?v=20261118"><script async src="https://www.googletagmanager.com/gtag/js?id=G-NR49LE183C"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-NR49LE183C');</script><script defer src="/assets/app.js?v=20261209"></script><script defer src="/assets/inquiry.js?v=20261118"></script>{extra_schema}</head><body>'''
def header(lang,path='/'):
 t=T[lang];return f'''<div class="top"><div class="wrap"><span>JINBA CARS · XINYU · CHINA</span><span><a href="mailto:jian5222@gmail.com">jian5222@gmail.com</a> · <a href="https://wa.me/8618079089999">+86 180 7908 9999</a> · {_tg.inner_topbar_link(lang)}</span></div></div><header class="header"><nav class="wrap nav"><a class="brand" href="/{lang}/"><span class="mark">J</span><span>JINBA CARS<small>USED CAR EXPORT</small></span></a><button class="hamb" onclick="toggleNav(this)" aria-label="Menu" aria-expanded="false" aria-controls="navlinks">☰</button><div class="navlinks" id="navlinks"><a href="/{lang}/">{t['home']}</a><a href="/{lang}/cars/">{t['inventory']}</a>{catalog_link(lang, "navigation")}<a href="/{lang}/about/">{t['about']}</a><a href="/{lang}/#process">{t['process']}</a><a href="/{lang}/contact/">{t['contact']}</a><span class="langs">{alt(lang,path)}</span><a class="quote" href="https://wa.me/8618079089999">{t['quote']}</a></div></nav></header>'''

VALUES={'fuel':{'EV':{'en':'EV','zh':'纯电','ru':'Электро','ar':'كهربائي'},'PHEV':{'en':'PHEV','zh':'插混','ru':'Гибрид PHEV','ar':'هجين PHEV'},'Hybrid':{'en':'Hybrid','zh':'混动','ru':'Гибрид','ar':'هجين'},'Diesel':{'en':'Diesel','zh':'柴油','ru':'Дизель','ar':'ديزل'},'Petrol':{'en':'Petrol','zh':'汽油','ru':'Бензин','ar':'بنزين'},'纯电':{'en':'EV','zh':'纯电','ru':'Электро','ar':'كهربائي'},'插混':{'en':'PHEV','zh':'插混','ru':'Гибрид PHEV','ar':'هجين PHEV'},'混动':{'en':'Hybrid','zh':'混动','ru':'Гибрид','ar':'هجين'},'柴油':{'en':'Diesel','zh':'柴油','ru':'Дизель','ar':'ديزل'}},'trans':{'自动':{'en':'Automatic','zh':'自动','ru':'Автомат','ar':'أوتوماتيك'},'手动':{'en':'Manual','zh':'手动','ru':'Механика','ar':'يدوي'}},'body_type':{'轿车':{'en':'Sedan','zh':'轿车','ru':'Седан','ar':'سيدان'},'SUV':{'en':'SUV','zh':'SUV','ru':'внедорожник','ar':'دفع رباعي'},'MPV':{'en':'MPV','zh':'MPV','ru':'минивэн','ar':'MPV'},'皮卡':{'en':'Pickup','zh':'皮卡','ru':'пикап','ar':'بيك أب'},'跑车':{'en':'Coupe','zh':'跑车','ru':'купе','ar':'كوبيه'}},'departure_port':{'上海港':{'en':'Shanghai Port','zh':'上海港','ru':'порт Шанхай','ar':'ميناء شنغهاي'},'天津港':{'en':'Tianjin Port','zh':'天津港','ru':'порт Тяньцзинь','ar':'ميناء تيانجين'},'广州港':{'en':'Guangzhou Port','zh':'广州港','ru':'порт Гуанчжоу','ar':'ميناء قوانغتشو'},'宁波港':{'en':'Ningbo Port','zh':'宁波港','ru':'порт Нинбо','ar':'ميناء نينغبو'},'青岛港':{'en':'Qingdao Port','zh':'青岛港','ru':'порт Циндао','ar':'ميناء تشينغداو'},'深圳港':{'en':'Shenzhen Port','zh':'深圳港','ru':'порт Шэньчжэнь','ar':'ميناء شنتشن'},'厦门港':{'en':'Xiamen Port','zh':'厦门港','ru':'порт Сямэнь','ar':'ميناء شيامن'}}}
def value(lang,key,raw):return VALUES.get(key,{}).get(raw,{}).get(lang,raw)
# 品牌中文名映射（详情页 headline 用）
BRAND_ZH={'BYD':'比亚迪','Haval':'哈弗','Chery':'奇瑞','Geely':'吉利','Changan':'长安','Li Auto':'理想','AITO':'问界','Volkswagen':'大众','MG':'名爵','Toyota':'丰田','Honda':'本田','Jetour':'捷途','Wuling':'五菱'}
def brand_name(lang,brand):return BRAND_ZH.get(brand,brand) if lang=='zh' else brand
def thumb_src(p):
 t=p.rsplit('.',1)[0]+'.th.webp'
 return t if (R/t.lstrip('/')).is_file() else p
try:
 from PIL import Image as _PIL
 def _img_w(p):
  try:
   with _PIL.open(R/str(p).lstrip('/')) as im:return im.width
  except Exception:return None
except Exception:
 def _img_w(p):return None
def srcset_attr(p):
 th=thumb_src(p)
 if th==p:return ''
 w=_img_w(p);tw=_img_w(th)
 if not w or not tw:return ''
 return ' srcset="'+esc(f'{th} {tw}w, {p} {w}w')+'"'
def title_for(v,lang):return v.get('title_i18n',{}).get(lang) or v['title']
def description_for(v,lang):return v.get('description_i18n',{}).get(lang) or T[lang]['desc']
def slugify(value):return re.sub(r'[^a-z0-9]+','-',value.lower()).strip('-')
def jsonld(data):return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')+'</script>'
# 2026-10-08：面包屑 JSON-LD 必须落在 <head>。原先它跟着 <nav> 一起返回，
# 结果 ld+json 位于 </head> 之后的 body 起始处 —— 部分爬虫与社交抓取器会忽略。
# 做法：breadcrumbs() 把 ld 暂存到 _PENDING_CRUMB_LD，由紧随其后的 head() 自动
# 读走并注入 <head>。这样 6 个调用点一行都不用改，也不会漏。
_PENDING_CRUMB_LD = ''


def breadcrumb_ld(items):
 data={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':name,'item':BASE+url} for i,(name,url) in enumerate(items)]}
 return jsonld(data)


def breadcrumbs(lang,items):
 global _PENDING_CRUMB_LD
 _PENDING_CRUMB_LD = breadcrumb_ld(items)
 links=' / '.join(f'<a href="{url}">{esc(name)}</a>' if i<len(items)-1 else f'<span>{esc(name)}</span>' for i,(name,url) in enumerate(items))
 return f'<nav class="breadcrumbs" aria-label="Breadcrumb">{links}</nav>'
def footer(lang):
 t=T[lang];l=L[lang];return f'''<footer><div class="wrap"><div class="footergrid"><div><h4>JINBA CARS</h4><p>{t['location']}</p>{buyer_link(lang)}{resource_links(lang)}{catalog_link(lang, "footer")}</div><div><h4>{t['inventory']}</h4><a href="/{lang}/cars/">{t['all']}</a><a href="/{lang}/brands/">{SEO_UI[lang]['brands']}</a><a href="/{lang}/categories/">{SEO_UI[lang]['categories']}</a></div><div><h4>{t['company']}</h4><a href="/{lang}/about/">{t['about']}</a><a href="/{lang}/contact/">{t['contact']}</a><a href="/{lang}/markets/">{SEO_UI[lang]['markets']}</a><a href="/{lang}/guides/">{SEO_UI[lang]['guides']}</a><a href="/{lang}/privacy/">{l['privacy']}</a><a href="/{lang}/terms/">{l['terms']}</a></div><div><h4>{t['contact']}</h4><a href="https://wa.me/8618079089999">WhatsApp: +86 180 7908 9999</a><a href="mailto:jian5222@gmail.com">jian5222@gmail.com</a>{_tg.inner_footer_link(lang)}</div>{_tg.inner_footer_channels(lang)}</div>{_tg.inner_footer_cta(lang)}<div class="copyright">© 2026 Jinba Auto Export. {t['rights']}</div></div></footer></body></html>'''
def card(v,lang):
 # v9 规范（2026-09-12 按用户截图对齐）：高清原图作主图，左上角年份+燃料+车身 徽标，
 # 下方车型名 / 库存号·里程·城市 / 2 行描述 / 价格行与详情页一致的贸易条款及出发港。
 t=T[lang];name=title_for(v,lang);ph=v['photos'][0] if v['photos'] else '/images/og-image.jpg';fuel=v['fuel'];displayfuel=value(lang,'fuel',fuel);body=value(lang,'body_type',v.get('body_type') or 'SUV');search=' '.join(v.get('title_i18n',{}).values())+' '+v['brand']+' '+v.get('stock_id','')+' '+''.join(ch for ch in v.get('stock_id','') if ch.isdigit())
 descline=f'<p class="desc-line">{esc({"en":"Availability and condition to be reconfirmed before quotation.","zh":"可售情况和车况须在报价前重新确认。","ru":"Наличие и состояние уточняются до расчёта цены.","ar":"يُعاد تأكيد التوافر والحالة قبل التسعير."}[lang])}</p>'
 price_note={"en":"Indicative listing price","zh":"挂牌参考价","ru":"Ориентировочная цена","ar":"سعر القائمة استرشادي"}[lang]
 city=esc(v.get('city') or '')
 try: _mi=f"{int(v.get('mileage_km') or 0):,} km"
 except Exception: _mi=esc(v.get('mileage') or '')
 meta=' · '.join(x for x in (esc(v['stock_id']),_mi,city) if x)
 return f'''<a class="card" data-car data-stock="{esc(v['stock_id'])}" data-search="{esc(search.lower())}" data-brand="{esc(v['brand'])}" data-fuel="{esc(fuel)}" data-year="{esc(v['year'])}" data-price="{esc(v.get('price_usd',0))}" data-port="{esc(v.get('departure_port',''))}" data-body="{esc(v.get('body_type',''))}" href="/{lang}/cars/{v['id']}/"><div class="photo"><img loading="lazy" decoding="async" width="720" height="540" src="{esc(ph)}" alt="{esc(name)}"><span class="photo-tags"><b>{esc(v['year'])}</b><span>{esc(displayfuel)}</span><span>{esc(body)}</span></span></div><div class="body"><h3>{esc(name)}</h3><div class="meta">{meta}</div>{descline}<div class="foot"><span class="price">{esc(v['price'])} <small class="cur">USD</small><small>{esc(price_note)}</small></span><span class="more">{t['details']} →</span></div></div></a>'''
def home(lang,V):
 t=T[lang]; hero=V[0]['photos'][0] if V and V[0].get('photos') else '/images/og-image.jpg'; featured=''.join(card(v,lang) for v in V[:6]); steps=''.join(f'<article class="step"><h3>{t[f"step{i}"]}</h3></article>' for i in range(1,7));desc=t['hero2']
 org={'@context':'https://schema.org','@type':'Organization','name':'Jinba Auto Export','url':BASE,'email':'jian5222@gmail.com','telephone':'+86 180 7908 9999','address':{'@type':'PostalAddress','addressLocality':'Xinyu','addressRegion':'Jiangxi','addressCountry':'CN'}}
 discover=''.join(f'<a class="linkcard" href="/{lang}/markets/{m["slug"]}/"><h3>{esc(m["names"][lang])}</h3><span>→</span></a>' for m in MARKETS)
 # FAQ 区块 + FAQPage schema（第三批文案基线包，四语言）
 FAQ_DATA={
  'en':[('What does FOB Shenzhen include when I buy used cars from China?','FOB Shenzhen covers the vehicle, pre-shipment inspection, export customs clearance in China and loading onto the vessel at Shekou/Yantian. Ocean freight, insurance and destination charges are yours — or switch to CIF Mombasa/Umm Qasr and we quote them included.'),
        ('How do you verify second hand cars from China before payment?','Every unit ships with a photo-complete inspection report: 168-point checklist, verified odometer, battery health test for EVs, and interior/exterior photo set. We also accept third-party inspectors at our yard before container loading.'),
        ('What documents do I receive with each shipment?','Commercial invoice, packing list, Bill of Lading, Certificate of Inspection (COI where required), export declaration, and — for EVs — battery/UN 3480 handling papers your clearing agent needs.'),
        ('Do you sell single cars or only wholesale?','We serve B2B buyers: minimum order is one container slot, typically 4–6 SUVs or 8–10 compact cars. Mixed-brand, mixed-fuel loads are welcome and common.'),
        ('Can I ship used EVs from China to Kenya?','Yes. We ship BYD EVs to Mombasa on CIF terms monthly, with state-of-charge compliance, COI and battery documentation prepared for KEBS and port clearance.'),
        ('How is the price of used BYD cars for export calculated?','Chinese market wholesale price for year/mileage/condition, converted at the day\'s rate. No hidden retail markup — our FOB price list updates as fleet units arrive weekly.'),
        ('Which destination ports do you cover?','Regular CIF service to Mombasa (Kenya), Umm Qasr (Iraq) and Jebel Ali (UAE transshipment); FOB Shenzhen worldwide. Roro options for oversize units on request.'),
        ('How long does shipping take?','Shekou → Mombasa typically 25–32 days; → Jebel Ali 18–24 days; → Umm Qasr 28–35 days, subject to sailing schedules. We confirm the exact vessel ETA with every booking.')],
  'zh':[('购买中国二手车时，FOB深圳价格包含什么？','FOB深圳包含车辆本身、装运前检测、中国出口报关以及蛇口/盐田港装船。海运费、保险与目的港费用由买方承担——也可改用CIF蒙巴萨/乌姆盖斯尔条款，由我们一并报价。'),
        ('付款之前如何核实车况？','每台车随附完整照片版检测报告：168项检测清单、实表里程核验、电动车电池健康度测试、内外观照片全集。装柜前也欢迎贵方委托第三方验车机构到场。'),
        ('每批 shipment 我会收到哪些单证？','商业发票、装箱单、提单（B/L）、检验证书（按目的国要求提供COI）、出口报关单；电动车另附电池/UN 3480处理文件，供清关行使用。'),
        ('可以只买一台吗，还是只做批发？','我们服务B端采购：最小起订为一个柜位，通常4–6台SUV或8–10台紧凑型轿车。支持多品牌、多燃料混装，这也是最常见的采购方式。'),
        ('纯电动车能发运到肯尼亚吗？','可以。我们每月按CIF条款发运比亚迪纯电车至蒙巴萨，电量符合海运标准，COI与电池文件按KEBS及港口清关要求备齐。'),
        ('出口比亚迪二手车的价格如何计算？','按年份/里程/车况对照中国国内批发行情，按当日汇率折算，无隐藏零售加价——FOB价目表随每周车队车源到仓更新。'),
        ('覆盖哪些目的港？','常规CIF服务：蒙巴萨（肯尼亚）、乌姆盖斯尔（伊拉克）、杰贝阿里（阿联酋中转）；FOB深圳可发全球。超尺寸车辆可安排Roro滚装。'),
        ('海运需要多长时间？','蛇口→蒙巴萨通常25–32天；→杰贝阿里18–24天；→乌姆盖斯尔28–35天，以实际船期为准。每次订舱都会确认确切到港时间。')],
  'ru':[('Что входит в цену FOB Шэньчжэнь при покупке б/у авто из Китая?','FOB Шэньчжэнь включает сам автомобиль, предпродажную проверку, таможенное оформление в Китае и погрузку на судно в портах Шекоу/Яньтянь. Морская доставка, страховка и сборы в порту назначения — за счёт покупателя, либо по CIF Момбаса/Умм-Каср всё включено в нашу цену.'),
        ('Как вы подтверждаете состояние б/у автомобилей из Китая до оплаты?','Каждая машина — с фотоотчётом на 168 пунктов, подтверждённым пробегом, тестом батареи для электромобилей и полным набором фото экстерьера/интерьера. Перед погрузкой контейнера можно пригласить своего инспектора.'),
        ('Какие документы я получу с каждой партией?','Инвойс, упаковочный лист, коносамент (B/L), сертификат осмотра (COI, где требуется), экспортную декларацию, а для электромобилей — документы на батарею (UN 3480) для вашего брокера.'),
        ('Какой минимальный заказ?','Мы работаем с B2B: минимум один контейнерный слот — обычно 4–6 кроссоверов или 8–10 компактных авто. Смешанные партии по маркам и типам топлива приветствуются и являются основным форматом.'),
        ('Можно ли отправить электромобиль из Китая в Кению?','Да. Мы ежемесячно отправляем BYD EV в Момбасу на условиях CIF: уровень заряда по морским нормам, COI и батарейные документы подготовлены для KEBS и портовой очистки.'),
        ('Как рассчитывается цена б/у BYD на экспорт?','По оптовым ценам рынка Китая за год/пробег/состояние по курсу дня. Без скрытых розничных наценок — прайс FOB обновляется еженедельно с приходом новых машин.'),
        ('Какие порты назначения вы обслуживаете?','Регулярный CIF: Момбаса (Кения), Умм-Каср (Ирак), Джебель-Али (ОАЭ, транзит); FOB Шэньчжэнь — по всему миру. Для негабарита возможен RoRo.'),
        ('Сколько идёт морская доставка?','Шекоу → Момбаса обычно 25–32 дня; → Джебель-Али 18–24 дня; → Умм-Каср 28–35 дней в зависимости от расписания. Точную ETA подтверждаем при каждом бронировании.')],
  'ar':[('ماذا تشمل أسعار FOB شنتشن عند شراء سيارات مستعملة من الصين؟','تشمل FOB شنتشن السيارة نفسها والفحص قبل الشحن والتخليص الجمركي في الصين والتحميل على السفينة في ميناء شيكيو/يانتيان. أما الشحن البحري والتأمين ورسوم الميناء فتُحسب على المشتري، أو اختر CIF مومباسا/أم قصر وسندرجها في السعر.'),
        ('كيف تتحققون من حالة السيارات قبل الدفع؟','كل سيارة مصحوبة بتقرير فحص من 168 نقطة مع صور كاملة، ومسافة موثقة، واختبار صحة البطارية للسيارات الكهربائية، وطقم صور خارجية وداخلية. ويمكنك إرسال فاحصك الخاص قبل تحميل الحاوية.'),
        ('ما المستندات التي أستلمها مع كل شحنة؟','فاتورة تجارية، قائمة تعبئة، بوليصة شحن، شهادة فحص (COI حيث يلزم)، بيان جمركي للتصدير، ولمركبات EV مستندات البطارية (UN 3480) التي يحتاجها مخلصك الجمركي.'),
        ('هل البيع بالجملة فقط؟','نخدم مشتري الأعمال: الحد الأدنى حجز حاوية واحدة، أي عادة 4–6 سيارات SUV أو 8–10 سيارات صغيرة. الشحنات المختلطة بالعلامة ونوع الوقود مرحب بها وهي الأكثر شيوعاً.'),
        ('هل يمكن شحن سيارات كهربائية مستعملة إلى كينيا؟','نعم. نشحن سيارات BYD الكهربائية إلى مومباسا شهرياً بشروط CIF، مع مستوى شحن مطابق للمعايير البحرية، وشهادة COI ومستندات البطارية جاهزة لمخالفة KEBS وتخليص الميناء.'),
        ('كيف يُحسب سعر سيارات BYD المستعملة للتصدير؟','وفق سعر الجملة في السوق الصينية حسب السنة والمسافة والحالة، محولاً بسعر الصرف اليومي، دون هامش تجزئة خفي — وتتحدث قائمة أسعار FOB أسبوعياً مع وصول سيارات الأساطيل.'),
        ('ما موانئ الوصول التي تغطونها؟','خدمة CIF منتظمة إلى مومباسا (كينيا) وأم قصر (العراق) وجبل علي (الإمارات، ترانزيت)؛ وFOB شنتشن إلى العالم كله. ويتوفر شحن RoRo للمركبات كبيرة الحجم.'),
        ('كم يستغرق الشحن البحري؟','شيكيو → مومباسا عادة 25–32 يوماً؛ → جبل علي 18–24 يوماً؛ → أم قصر 28–35 يوماً بحسب جدول الإبحار. ونؤكد الموعد الفعلي للوصول مع كل حجز.')]}
 # Keep public answers tied to a selected vehicle and current route, not an
 # unverified blanket inspection, shipment schedule, MOQ or document promise.
 SAFE_FAQ={
  'en':[('What is included in an export quote?','The written quote will list the selected vehicle, price, trade term, export port and separately quoted shipping costs.'),('How can I check a vehicle before payment?','Request available photos and condition information. We can discuss an independent inspection for the selected vehicle.'),('Which documents are required?','Requirements depend on the vehicle and destination. We will confirm the document list before purchase.'),('Can I buy one vehicle?','Tell us your quantity and destination. We will check whether single-unit or consolidated shipping is available.'),('Can a used EV be shipped to my country?','We will check the selected vehicle, carrier requirements and local import rules before quoting.'),('How is the price confirmed?','Listing prices are indicative. Current availability, vehicle price and export costs are reconfirmed in writing.'),('Which destination ports are possible?','Share your destination port and we will check current routing and carrier options.'),('How long does shipping take?','Transit time depends on the route, carrier and booking date. We will provide a current estimate with the quote.')],
  'zh':[('出口报价包含什么？','书面报价会列明具体车辆、车价、贸易条款、出港口及另计的运输费用。'),('付款前如何核验车辆？','请索取现有照片和车况资料，并讨论针对该车的第三方验车。'),('需要哪些单证？','要求取决于车辆和目的国，采购前会确认文件清单。'),('可以只买一台吗？','请告知数量和目的地，我们会核实单车或拼柜发运是否可行。'),('二手电动车能发到我的国家吗？','报价前会核查所选车辆、承运人要求和目的国进口规则。'),('价格如何确认？','页面价格仅供参考，可售情况、车价及出口费用以书面确认为准。'),('可以发往哪些目的港？','请提供目的港，我们会核查当期路线和承运人方案。'),('海运需要多久？','时效取决于路线、承运人和订舱日期，报价时提供当期估计。')],
  'ru':[('Что входит в экспортное предложение?','В письменном предложении укажем машину, цену, условие поставки, порт и отдельно рассчитанные расходы на доставку.'),('Как проверить машину до оплаты?','Запросите доступные фото и сведения о состоянии. Можно обсудить независимый осмотр выбранной машины.'),('Какие документы нужны?','Требования зависят от машины и страны назначения; список подтверждаем до покупки.'),('Можно купить одну машину?','Укажите количество и порт; мы проверим возможность одиночной или сборной отправки.'),('Можно отправить подержанный электромобиль в мою страну?','До расчёта проверим машину, требования перевозчика и правила импорта.'),('Как подтверждается цена?','Цены в объявлениях ориентировочные; наличие, цена и расходы подтверждаются письменно.'),('Какие порты доступны?','Сообщите порт назначения, и мы проверим текущие маршруты и перевозчиков.'),('Сколько длится доставка?','Срок зависит от маршрута, перевозчика и даты бронирования; актуальную оценку дадим с предложением.')],
  'ar':[('ماذا يشمل عرض التصدير؟','يذكر العرض المكتوب السيارة والسعر وشرط التجارة وميناء المغادرة وتكاليف الشحن المنفصلة.'),('كيف أتحقق من السيارة قبل الدفع؟','اطلب الصور ومعلومات الحالة المتاحة، ويمكن مناقشة فحص مستقل للسيارة المختارة.'),('ما المستندات المطلوبة؟','تعتمد المتطلبات على السيارة والوجهة، ونؤكد القائمة قبل الشراء.'),('هل يمكن شراء سيارة واحدة؟','أرسل الكمية والوجهة لنتحقق من خيار شحن سيارة واحدة أو الشحن المجمّع.'),('هل يمكن شحن سيارة كهربائية مستعملة إلى بلدي؟','نتحقق من السيارة ومتطلبات الناقل وقواعد الاستيراد قبل التسعير.'),('كيف يؤكد السعر؟','أسعار القوائم استرشادية؛ يؤكد التوافر والسعر والتكاليف كتابةً.'),('ما الموانئ المتاحة؟','أرسل ميناء الوصول لنتحقق من المسار والناقل المتاحين.'),('كم يستغرق الشحن؟','تعتمد المدة على المسار والناقل وموعد الحجز؛ نقدم تقديراً حديثاً مع العرض.')]
 }
 faq=SAFE_FAQ[lang]
 faq_html=''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in faq)
 faq_schema={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faq]}
 faq_sec=f'<section class="section alt" id="faq"><div class="wrap"><div class="head"><div><div class="kicker">FAQ</div><h2>{"Frequently asked questions" if lang=="en" else {"zh":"常见问题","ru":"Частые вопросы","ar":"الأسئلة الشائعة"}[lang]}</h2></div></div><div class="faqlist">{faq_html}</div></div></section>'
 return head(lang,f"Jinba Auto Export | {t['inventory']}",desc,'/',image=hero,extra_schema=jsonld(org)+jsonld(faq_schema))+header(lang,'/')+f'''<main><section class="hero"><div class="wrap hero-grid"><div><div class="eyebrow">XINYU · JIANGXI · CHINA</div><h1>{t['hero'].replace('world.','<em>world.</em>').replace('全球。','<em>全球。</em>')}</h1><p>{t['hero2']}</p><div class="actions"><a class="btn primary" href="/{lang}/cars/">{t['browse']}</a><a class="btn secondary" data-track="whatsapp" href="https://wa.me/8618079089999">{t['advisor']}</a></div></div><div class="hero-img"><img width="720" height="540" fetchpriority="high" src="{hero}" alt="Jinba Auto Export vehicle"></div></div></section><div class="wrap stats"><div class="stat"><b>{len(V)}</b><span>{t['inventory']}</span></div><div class="stat"><b>{sum(len(v["photos"]) for v in V)}</b><span>AVAILABLE PHOTOS</span></div><div class="stat"><b>4</b><span>LANGUAGES</span></div><div class="stat"><b>1-to-1</b><span>{t['advisor']}</span></div></div><section class="section"><div class="wrap"><div class="head"><div><div class="kicker">{t['stock']}</div><h2>{t['popular']}</h2></div><a href="/{lang}/cars/">{t['all']} →</a></div><div class="grid">{featured}</div></div></section><section class="section alt"><div class="wrap"><div class="head"><div><div class="kicker">GLOBAL DELIVERY</div><h2>{SEO_UI[lang]['markets']}</h2></div><a href="/{lang}/markets/">{SEO_UI[lang]['markets']} →</a></div><div class="linkgrid compact">{discover}</div></div></section><section class="section" id="process"><div class="wrap"><div class="head"><div><div class="kicker">EXPORT PROCESS</div><h2>{t['steps']}</h2></div></div><div class="steps">{steps}</div></div></section>{faq_sec}<section class="section"><div class="wrap cta"><div><h2>{t['cta']}</h2><p>{t['ctap']}</p></div><a class="btn" data-track="whatsapp" href="https://wa.me/8618079089999">{t['whatsapp']} →</a></div></section></main>'''+footer(lang)
ABOUT={
'en':dict(title='About Jinba Auto Export',desc='Jinba Auto Export is a used car export company in Xinyu, Jiangxi, China — verified inventory, export documents and shipping coordinated by one dedicated team.',intro='Jinba Auto Export is a used car export company based in Xinyu, Jiangxi, China. We help buyers worldwide source verified used vehicles and coordinate export documents and shipping with one dedicated team.',who_h='Who we are',who='Xinyu, in Jiangxi province, is one of China\'s established used car trading hubs. We work directly with local dealers and owners to keep a live inventory of export-ready vehicles — each published with a clear stock number, current details and available photos.',what_h='What we do',what=['Real inventory with clear stock numbers','Condition reconfirmation before payment','Written quotations separating vehicle price and shipping','Export documents and customs clearance','Container or RoRo shipping to the destination port','Support in English, Chinese, Russian and Arabic'],why_h='Why work with us',why=['One-to-one export advisor for every inquiry','Verified, published inventory — no generic price lists','Written quotations with trade terms and included costs','Documents, customs and shipping handled in one place','Multilingual team for EN, ZH, RU and AR buyers'],cta='Tell us which vehicle you need.' ),
'zh':dict(title='关于金霸汽车出口',desc='金霸汽车出口是位于中国江西新余的二手车出口企业——真实库存、出口文件与国际运输由专属团队一站式协调。',intro='金霸汽车出口位于中国江西省新余市，是一家专业的二手车出口企业，协助全球买家采购真实车源，并由专属团队一站式协调出口文件、报关与国际运输。',who_h='我们是谁',who='江西新余是中国重要的二手车集散地之一。我们直接与本地车商和车主合作，维护一份实时更新的可出口车辆库存，每台车都带有清晰的库存编号、车辆资料和现有照片。',what_h='我们做什么',what=['真实库存，库存编号清晰可查','付款前重新确认车辆状态','书面报价分别列明车价与运输费用','出口文件与报关清关','集装箱或滚装船运输至目的港','支持中文、英文、俄文和阿拉伯文服务'],why_h='为什么选择我们',why=['每位询盘配备一对一出口顾问','真实已发布库存，绝不发送通用价目表','书面报价，明确贸易条款与包含费用','文件、报关与运输一站式处理','面向中英俄阿买家的多语言团队'],cta='告诉我们你需要什么车。'),
'ru':dict(title='О компании Jinba Auto Export',desc='Jinba Auto Export — экспорт подержанных автомобилей из Китая (Синьюй, Цзянси): проверенный ассортимент, документы и доставка одной командой.',intro='Jinba Auto Export — компания по экспорту подержанных автомобилей из Синьюя, провинция Цзянси, Китай. Помогаем покупателям по всему миру подобрать проверенные автомобили и согласовать экспортные документы и доставку с одной командой.',who_h='Кто мы',who='Синьюй в провинции Цзянси — один из крупных центров торговли подержанными автомобилями в Китае. Мы работаем напрямую с местными дилерами и владельцами, поддерживая актуальный ассортимент автомобилей, готовых к экспорту, с четким номером, данными и фото.',what_h='Что мы делаем',what=['Реальный ассортимент с номерами','Подтверждение состояния до оплаты','Письменное предложение с раздельной ценой и доставкой','Экспортные документы и таможня','Контейнер или RoRo до порта назначения','Поддержка на английском, китайском, русском и арабском'],why_h='Почему мы',why=['Личный консультант по каждому запросу','Проверенный опубликованный ассортимент','Письменные условия поставки и расходов','Документы, таможня и доставка в одном месте','Многоязычная команда для EN, ZH, RU, AR'],cta='Скажите, какой автомобиль вам нужен.'),
'ar':dict(title='عن Jinba Auto Export',desc='Jinba Auto Export شركة تصدير سيارات مستعملة في شينيو، جيانغشي، الصين — مخزون موثّق ووثائق تصدير وشحن عبر فريق واحد.',intro='Jinba Auto Export شركة تصدير سيارات مستعملة مقرها شينيو، جيانغشي، الصين. نساعد المشترين حول العالم في الحصول على سيارات موثّقة وتنسيق وثائق التصدير والشحن مع فريق واحد مخصص.',who_h='من نحن',who='شينيو في مقاطعة جيانغشي من مراكز تجارة السيارات المستعملة الراسخة في الصين. نعمل مباشرة مع الوكلاء والمالكين المحليين لنقدم مخزوناً حياً من سيارات جاهزة للتصدير، لكل منها رقم مخزون واضح وبيانات وصور متاحة.',what_h='ماذا نقدم',what=['مخزون حقيقي بأرقام مخزون واضحة','إعادة تأكيد الحالة قبل الدفع','عروض مكتوبة تفصل سعر السيارة عن الشحن','وثائق التصدير والتخليص الجمركي','شحن بالحاويات أو RoRo إلى ميناء الوجهة','دعم بالإنجليزية والصينية والروسية والعربية'],why_h='لماذا تختارنا',why=['مستشار تصدير مخصص لكل استفسار','مخزون موثّق منشور وليس قوائم أسعار عامة','عروض مكتوبة بشروط التجارة والتكاليف المشمولة','الوثائق والجمارك والشحن في مكان واحد','فريق متعدد اللغات للمشترين EN وZH وRU وAR'],cta='أخبرنا بالسيارة التي تحتاجها.')}
ABOUT['en'].update(desc='JINBA CARS coordinates inquiries for used vehicles sourced in China. Vehicle details and export terms are reconfirmed before purchase.',intro='Tell us the vehicle models and destination you need. We will check the selected listings and discuss documentation and shipping options.',who='Our website presents vehicle listings from China for buyer inquiry. A listing is not a confirmation that JINBA owns or currently holds that vehicle.',what=['Review a selected vehicle and available photos','Reconfirm availability and condition before payment','Provide written vehicle and shipping quotations','Discuss required export documents by destination'],why=['Direct contact for each inquiry','Vehicle-specific checks before a purchase decision','Written trade terms and included costs','Independent inspection can be discussed'])
ABOUT['zh'].update(desc='JINBA CARS 协调中国来源二手车询盘。采购前逐车确认资料及出口条款。',intro='告诉我们所需车型和目的地，我们核查所选车辆信息并讨论文件与运输方案。',who='网站展示中国来源车辆供买家询问。挂牌信息并不表示 JINBA 已持有该车或确认其当前可售。',what=['核查所选车辆及现有照片','付款前确认可售情况和车况','提供区分车价与运输的书面报价','按目的地讨论出口文件'],why=['逐条回应采购询盘','采购决定前核查具体车辆','书面列明贸易条款及费用','可讨论独立第三方验车'])
ABOUT['ru'].update(desc='JINBA CARS обрабатывает запросы на подержанные автомобили из Китая. Сведения и экспортные условия подтверждаются до покупки.',intro='Расскажите, какие модели и пункт назначения вам нужны. Мы проверим выбранные объявления и обсудим документы и доставку.',who='На сайте показаны объявления об автомобилях из Китая. Объявление не означает, что машина принадлежит JINBA или сейчас имеется в наличии.',what=['Проверка выбранной машины и доступных фото','Подтверждение наличия и состояния до оплаты','Письменное предложение с отдельной стоимостью доставки','Уточнение документов по стране назначения'],why=['Ответ на каждый запрос','Проверка конкретной машины до покупки','Письменные условия и расходы','Возможность обсудить независимый осмотр'])
ABOUT['ar'].update(desc='تنسق JINBA CARS الاستفسارات عن السيارات المستعملة من الصين. تؤكد تفاصيل السيارة وشروط التصدير قبل الشراء.',intro='أخبرنا بالطرازات والوجهة المطلوبة. نتحقق من القوائم المختارة ونناقش المستندات وخيارات الشحن.',who='يعرض الموقع قوائم سيارات من الصين للاستفسار. لا تعني القائمة أن JINBA تملك السيارة أو أنها متاحة حالياً.',what=['مراجعة السيارة المختارة والصور المتاحة','تأكيد التوافر والحالة قبل الدفع','عرض مكتوب يفصل سعر السيارة والشحن','مناقشة المستندات حسب الوجهة'],why=['رد مباشر على كل استفسار','فحص السيارة المختارة قبل الشراء','شروط وتكاليف مكتوبة','إمكانية مناقشة فحص مستقل'])
def about_page(lang,V):
 t=T[lang];a=ABOUT[lang];items=''.join(f'<li>{esc(x)}</li>' for x in a['what']);why=''.join(f'<li>{esc(x)}</li>' for x in a['why']);steps=''.join(f'<article class="step"><h3>{t[f"step{i}"]}</h3></article>' for i in range(1,7));crumb=breadcrumbs(lang,[(t['home'],f'/{lang}/'),(t['about'],f'/{lang}/about/')]);schema={'@context':'https://schema.org','@type':'AboutPage','name':a['title'],'description':a['desc'],'mainEntity':organization()}
 return head(lang,f"{a['title']} | Jinba Auto Export",a['desc'],'/about/',page_type='website',extra_schema=jsonld(schema))+header(lang,'/about/')+f'''<section class="pagehead"><div class="wrap"><h1>{esc(a['title'])}</h1><p>{esc(a['intro'])}</p></div></section><main class="section"><article class="wrap contentpage">{crumb}<h2>{esc(a['who_h'])}</h2><p>{esc(a['who'])}</p><h2>{esc(a['what_h'])}</h2><ul class="checklist">{items}</ul><h2>{t['steps']}</h2><div class="steps">{steps}</div><h2>{esc(a['why_h'])}</h2><ul class="checklist">{why}</ul><div class="checkpanel"><h2>{t['cta']}</h2><p>{t['ctap']}</p><div class="actions"><a class="btn primary" data-track="whatsapp" href="https://wa.me/8618079089999">{t['whatsapp']} →</a><a class="btn" href="/{lang}/contact/">{t['contact']} →</a></div></div></article></main>'''+footer(lang)
def inventory(lang,V):
 # V 在数据源头已按 id 降序排好（新上架在前）；此处再排一次是防御性的自洽保障，
 # 口径与首页 rebuild_home_v7.py 的 featured 一致。
 V=sorted(V,key=lambda x:-int(x['id']))
 t=T[lang];brands=sorted(set(v['brand'] for v in V if v['brand']));fuels=sorted(set(v['fuel'] for v in V if v['fuel']));years=sorted(set(v['year'] for v in V if v['year']),reverse=True)
 stockdesc={
  'en':f"Browse {len(V)} published vehicle listings from China. Reconfirm each vehicle's availability, condition, price and export eligibility before ordering.",
  'zh':f"浏览 {len(V)} 条中国来源车辆信息。下单前逐车确认可售情况、车况、价格及出口资格。",
  'ru':f"Смотрите {len(V)} опубликованных объявлений об автомобилях из Китая. До заказа уточните наличие, состояние, цену и возможность экспорта каждой машины.",
  'ar':f"تصفح {len(V)} قائمة سيارات منشورة من الصين. تأكد من توافر كل سيارة وحالتها وسعرها وأهلية تصديرها قبل الطلب.",
 }[lang]
 opts=lambda xs,label: '<option value="">'+label+'</option>'+''.join(f'<option>{esc(x)}</option>' for x in xs);fuelopts='<option value="">'+t['anyfuel']+'</option>'+''.join(f'<option value="{esc(x)}">{esc(value(lang,"fuel",x))}</option>' for x in fuels)
 ports=sorted(set(v.get('departure_port','') for v in V if v.get('departure_port')));bodytypes=sorted(set(v.get('body_type','') for v in V if v.get('body_type')))
 # 价格区间选项（USD，分档随库存价格分布自适应）
 _prices=sorted(int(v.get('price_usd') or 0) for v in V if v.get('price_usd'))
 _bands=[]
 if _prices:
  _lo=(_prices[0]//1000)*1000;_hi=((_prices[-1]+999)//1000)*1000;_step=10000 if _hi-_lo>40000 else 5000
  _a=_lo
  while _a<_hi:
   _b=min(_a+_step,_hi);_bands.append((_a,_b));_a=_b
 FBAND={ 'en':lambda a,b:f'${a:,} – ${b:,}','zh':lambda a,b:f'{a:,} – {b:,} 美元','ru':lambda a,b:f'{a:,} – {b:,} $','ar':lambda a,b:f'{a:,} – {b:,} دولار'}
 bandopts='<option value="">'+t['anyprice']+'</option>'+''.join(f'<option value="{a}-{b}">{FBAND[lang](a,b)}</option>' for a,b in _bands)
 filterlabels={'en':('Body Type','Fuel Type','Price Range','Brand','Export Port','All bodies'),
  'zh':('车身类型','燃料类型','价格区间','品牌','发运港','全部车型'),
  'ru':('Кузов','Топливо','Диапазон цен','Марка','Порт отправления','Все кузова'),
  'ar':('نوع الهيكل','نوع الوقود','نطاق السعر','العلامة','ميناء الشحن','كل الهياكل')}[lang]
 bodyopts='<option value="">'+filterlabels[5]+'</option>'+''.join(f'<option value="{esc(x)}">{esc(value(lang,"body_type",x))}</option>' for x in bodytypes)
 portopts='<option value="">'+filterlabels[4]+'</option>'+''.join(f'<option value="{esc(x)}">{esc(value(lang,"departure_port",x))}</option>' for x in ports)
 return head(lang,f"{t['inventory']} | Jinba Auto Export",stockdesc,'/cars/')+header(lang,'/cars/')+f'''<section class="pagehead"><div class="wrap"><h1>{t['inventory']}</h1><p><strong id="resultCount" aria-live="polite">{len(V)}</strong> · {t['stock']}</p></div></section><main class="section"><div class="wrap">{model_links(lang, "inventory")}<div class="filters filters-v8"><input id="q" placeholder="{t['search']}"><select id="body" aria-label="{filterlabels[0]}">{bodyopts}</select><select id="fuel" aria-label="{filterlabels[1]}">{fuelopts}</select><select id="price" aria-label="{filterlabels[2]}">{bandopts}</select><select id="brand" aria-label="{filterlabels[3]}">{opts(brands,t['anybrand'])}</select><select id="port" aria-label="{filterlabels[4]}">{portopts}</select><button onclick="filterCars()">{t['filter']}</button></div><div class="grid" data-progressive>{''.join(card(v,lang) for v in V)}</div></div></main>'''+footer(lang)
def directory_page(lang,title,desc,path,links):
 items=''.join(f'<a class="linkcard" href="{url}"><h2>{esc(name)}</h2><p>{esc(note)}</p><span>→</span></a>' for name,url,note in links)
 crumb=breadcrumbs(lang,[(T[lang]['home'],f'/{lang}/'),(title,f'/{lang}{path}')])
 return head(lang,f'{title} | Jinba Auto Export',desc,path)+header(lang,path)+f'''<section class="pagehead"><div class="wrap"><h1>{esc(title)}</h1><p>{esc(desc)}</p></div></section><main class="section"><div class="wrap">{crumb}<div class="linkgrid">{items}</div></div></main>'''+footer(lang)
def market_index(lang):
 ui=SEO_UI[lang];links=[(m['names'][lang],f'/{lang}/markets/{m["slug"]}/',MARKET_COPY[lang]['intro'].format(market=m['names'][lang])) for m in MARKETS]
 return directory_page(lang,ui['markets'],ui['quote'],'/markets/',links)
def market_page(lang,market,V):
 ui=SEO_UI[lang];name=market['names'][lang];copy=MARKET_COPY[lang];special=None;path=f'/markets/{market["slug"]}/';crumb=breadcrumbs(lang,[(T[lang]['home'],f'/{lang}/'),(ui['markets'],f'/{lang}/markets/'),(name,f'/{lang}{path}')])
 if special:
  title=special['title'];intro=special['intro'];body=special['body'];desc=special['description'];sections=''.join(f'<section><h2>{esc(h)}</h2><p>{esc(p)}</p></section>' for h,p in special['sections']);faqs=''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in special['faqs']);faq_schema={'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in special['faqs']]};message=quote_plus(special['whatsapp']);preferred=[v for v in V if str(v['id']) in set(MARKET_DETAILS.get(market['slug'],{}).get('preferred_ids',[]))];vehicles=''.join(card(v,lang) for v in preferred);check=''.join(f'<li>{esc(x)}</li>' for x in copy['items'])
  return head(lang,title if 'Jinba' in title or '金霸' in title or 'جينبا' in title else f'{title} | Jinba Auto Export',desc,path,extra_schema=jsonld(faq_schema))+header(lang,path)+f'''<section class="pagehead"><div class="wrap"><h1>{esc(special['title'])}</h1><p>{esc(intro)}</p></div></section><main><section class="section"><article class="wrap contentpage">{crumb}<p class="lead">{esc(body)}</p>{sections}<div class="checkpanel"><h2>{ui['check']}</h2><ul>{check}</ul><div class="actions"><a class="btn primary" data-track="whatsapp" data-market="{market['slug']}" href="https://wa.me/8618079089999?text={message}">WhatsApp →</a><a class="btn" href="/{lang}/contact/?market={market['slug']}&amp;utm_source=organic&amp;utm_medium=landing_page&amp;utm_campaign={market['slug']}">{ui['quote']} →</a></div></div><section><h2>FAQ</h2>{faqs}</section></article></section><section class="section alt"><div class="wrap"><div class="head"><h2>{ui['available']}</h2><a href="/{lang}/cars/?utm_source=organic&amp;utm_medium=landing_page&amp;utm_campaign={market['slug']}">{ui['all']} →</a></div><div class="grid">{vehicles}</div></div></section></main>'''+footer(lang)
 intro=copy['intro'].format(market=name);body=copy['body'].format(market=name);check=''.join(f'<li>{esc(x)}</li>' for x in copy['items']);vehicles=''.join(card(v,lang) for v in V[:12]);title=f'{T[lang]["inventory"]} — {name}' if lang!='en' else f'Used cars from China to {name}'
 return head(lang,f'{title} | Jinba Auto Export',intro,path)+header(lang,path)+f'''<section class="pagehead"><div class="wrap"><h1>{esc(title)}</h1><p>{esc(intro)}</p></div></section><main><section class="section"><div class="wrap contentpage">{crumb}<p class="lead">{esc(body)}</p><div class="checkpanel"><h2>{ui['check']}</h2><ul>{check}</ul><a class="btn primary" href="/{lang}/contact/?market={market['slug']}">{ui['quote']} →</a></div></div></section><section class="section alt"><div class="wrap"><div class="head"><h2>{ui['available']}</h2><a href="/{lang}/cars/">{ui['all']} →</a></div><div class="grid">{vehicles}</div></div></section></main>'''+footer(lang)
def brand_index(lang,V):
 ui=SEO_UI[lang];brands=sorted(set(v['brand'] for v in V));links=[]
 descs={'en':f'Browse used cars by brand for export from China. Compare {len(brands)} brands including BYD, Chery, Haval, Volkswagen and MG — price, year, mileage and fuel type in one place.','zh':f'按品牌浏览可出口中国的二手车，覆盖{len(brands)}个品牌：比亚迪、奇瑞、哈弗、大众、MG等，集中对比价格、年份、里程和燃料类型。','ru':f'Подержанные автомобили на экспорт из Китая по маркам: {len(brands)} брендов, включая BYD, Chery, Haval, Volkswagen и MG. Сравните цену, год, пробег и топливо.','ar':f'تصفح السيارات المستعملة للتصدير من الصين حسب العلامة: {len(brands)} علامة منها BYD وChery وHaval وVolkswagen وMG، مع مقارنة السعر والسنة والمسافة والوقود.'}
 for brand in brands:
  count=sum(v['brand']==brand for v in V);links.append((brand,f'/{lang}/brands/{slugify(brand)}/',f'{count} · {ui["available"]}'))
 return directory_page(lang,ui['brands'],descs[lang],'/brands/',links)
def brand_page(lang,brand,V):
 ui=SEO_UI[lang];cars=[v for v in V if v['brand']==brand];path=f'/brands/{slugify(brand)}/'
 title={'en':f'Used {brand} Cars from China for Export | JINBA CARS','zh':f'{brand}中国二手车采购与出口 | 金霸 JINBA CARS','ru':f'Б/у {brand} из Китая на экспорт | JINBA CARS','ar':f'سيارات {brand} مستعملة من الصين للتصدير | JINBA CARS'}[lang]
 desc={'en':f'Compare used {brand} cars from China by year, mileage, price and powertrain. View photos and ask JINBA CARS to confirm availability and export quotation.','zh':f'按年份、里程、参考价和能源比较中国来源的{brand}二手车，查看车辆照片，通过 WhatsApp 联系金霸汽车核实可售状态与出口报价。','ru':f'Сравните б/у {brand} из Китая по году, пробегу, цене и двигателю. Посмотрите фото и уточните наличие и экспортную цену через WhatsApp.','ar':f'قارن سيارات {brand} المستعملة من الصين حسب السنة والمسافة والسعر والوقود. شاهد الصور وأكد التوافر وعرض التصدير مع JINBA CARS عبر واتساب.'}[lang]
 crumb=breadcrumbs(lang,[(T[lang]['home'],f'/{lang}/'),(ui['brands'],f'/{lang}/brands/'),(brand,f'/{lang}{path}')])
 schema=jsonld(collection_schema(lang,path,title,cars))
 return head(lang,title,desc,path,image=cars[0]['photos'][0] if cars else '/images/og-image.jpg',extra_schema=schema)+header(lang,path)+f'<section class="pagehead"><div class="wrap"><h1>{esc(title.split(" | ")[0])}</h1><p>{esc(desc)}</p></div></section><main class="section"><div class="wrap">{crumb}{mc.links(lang,mc.groups(V),brand)}{brand_intro(lang,brand,cars)}<div class="grid">'+''.join(card(v,lang) for v in cars)+'</div>'+related(lang)+'</div></main>'+footer(lang)

def category_index(lang,V):
 ui=SEO_UI[lang];fuelmap={'ev':'EV','phev':'PHEV','petrol':'Petrol','diesel':'Diesel'};links=[]
 descs={'en':f'Explore export-ready used cars from China by category — {sum(v["fuel"]==f for v in V for f in ("纯电","Petrol"))} EV and petrol vehicles plus PHEV and diesel, with written export quotations.','zh':f'按类别浏览中国出口二手车——纯电、插电混动、汽油和柴油共{len(V)}台，均提供书面出口报价。','ru':f'Подержанные автомобили из Китая по категориям: электромобили, гибриды PHEV, бензин и дизель — {len(V)} машин с письменным предложением на экспорт.','ar':f'استعرض السيارات المستعملة من الصين حسب الفئة: كهربائية وهجينة PHEV وبنزين وديزل — {len(V)} سيارة مع عروض تصدير مكتوبة.'}
 for slug,raw in fuelmap.items():
  count=sum(v['fuel']==raw for v in V);links.append((CATEGORY_NAMES[slug][lang],f'/{lang}/categories/{slug}/',f'{count} · {ui["available"]}'))
 return directory_page(lang,ui['categories'],descs[lang],'/categories/',links)
def category_page(lang,slug,V):
 ui=SEO_UI[lang];fuelmap={'ev':'EV','phev':'PHEV','petrol':'Petrol','diesel':'Diesel','hybrid':'Hybrid'};cars=[v for v in V if v['fuel']==fuelmap[slug]];name=CATEGORY_NAMES[slug][lang];path=f'/categories/{slug}/';desc=f'{len(cars)} · {ui["available"]} · {name}';crumb=breadcrumbs(lang,[(T[lang]['home'],f'/{lang}/'),(ui['categories'],f'/{lang}/categories/'),(name,f'/{lang}{path}')])
 # EV 页专属 SEO 文案 + CollectionPage schema（第三批文案基线包）
 ev_copy={
  'en':{'title':'Used EV Listings from China | Jinba Cars',
        'desc':'Browse used EV listings sourced in China. Ask us to reconfirm each vehicle’s availability, location, condition and export eligibility before quotation.',
        'intro':'Browse EV listings sourced in China, including BYD models. For a selected vehicle, ask us to reconfirm availability, location, condition, battery information and export eligibility. The vehicle price, departure port, trade term and shipping requirements are confirmed in a written quotation.'},
  'zh':{'title':'中国二手电动车信息 | 金霸汽车',
        'desc':'浏览中国来源的二手电动车信息。询价前请逐车确认可售情况、所在地、车况及出口资格。',
        'intro':'浏览中国来源的二手电动车信息，包括比亚迪车型。选定车辆后，请向我们确认可售情况、所在地、车况、电池资料和出口资格。车价、出港口、贸易条款及运输要求以书面报价为准。'},
  'ru':{'title':'Объявления о подержанных электромобилях из Китая | Jinba Cars',
        'desc':'Смотрите объявления об электромобилях из Китая. Наличие, местонахождение, состояние и возможность экспорта подтверждаются по каждой машине до расчёта цены.',
        'intro':'Смотрите объявления об электромобилях из Китая, включая модели BYD. По выбранной машине запросите подтверждение наличия, местонахождения, состояния, данных батареи и права на экспорт. Цена, порт отправления, условия поставки и требования перевозчика указываются в письменном предложении.'},
  'ar':{'title':'قوائم السيارات الكهربائية المستعملة من الصين | جينبا',
        'desc':'تصفح قوائم السيارات الكهربائية المستعملة من الصين. يرجى تأكيد التوافر والموقع والحالة وأهلية التصدير لكل سيارة قبل التسعير.',
        'intro':'تصفح قوائم السيارات الكهربائية من الصين، بما فيها طرازات BYD. اطلب تأكيد توافر السيارة المختارة وموقعها وحالتها وبيانات بطاريتها وأهلية تصديرها. يُحدد السعر وميناء المغادرة وشرط التجارة ومتطلبات الشحن في عرض مكتوب.'}}
 is_ev=(slug=='ev')
 if is_ev and lang in ev_copy:
  c=ev_copy[lang];title=c['title'];desc=c['desc'];intro=f'<section class="pagehead"><div class="wrap"><h1>{esc(name)} · {T[lang]["export"] if "export" in T[lang] else name}</h1><p>{c["intro"]}</p></div></section>'
  schema=f'<script type="application/ld+json">{{"@context":"https://schema.org","@type":"CollectionPage","name":"{esc(name)}","url":"{BASE}/{lang}{path}","description":"{esc(desc)}","inLanguage":"{lang}","about":{{"@type":"ItemList","numberOfItems":{len(cars)}}}}}</script>'
 else:
  title=f'{name} | Jinba Auto Export';intro=f'<section class="pagehead"><div class="wrap"><h1>{esc(name)}</h1><p>{esc(desc)}</p></div></section>';schema=''
 return head(lang,title,desc,path,image=cars[0]['photos'][0] if cars else '/images/og-image.jpg',extra_schema=schema)+header(lang,path)+intro+f'<main class="section"><div class="wrap">{crumb}<div class="grid">{"".join(card(v,lang) for v in cars)}</div></div></main>'+footer(lang)
def guide_index(lang):
 ui=SEO_UI[lang];links=[(g['titles'][lang],f'/{lang}/guides/{g["slug"]}/',SAFE_GUIDE_COPY[lang][0]) for g in GUIDES]
 return directory_page(lang,ui['guides'],ui['check'],'/guides/',links)
SAFE_GUIDE_COPY={
 'en':['Use this checklist to discuss sourcing a used vehicle from China. Each vehicle, route and destination must be checked separately.','Before paying, confirm the vehicle identity, ownership, current availability, year, mileage, condition and available photos. Request an independent inspection when appropriate.','Ask for a written quote that separates vehicle price, trade term, export port, freight, insurance and destination charges. Shipping time and required documents depend on the carrier and destination.','Check import eligibility, steering position, age, emissions, taxes and local registration with the destination authority or a licensed customs broker.'],
 'zh':['本指南用于讨论从中国采购二手车；每台车、路线和目的地都需单独核实。','付款前确认车辆身份、权属、当前可售状态、年份、里程、车况及现有照片；必要时委托独立验车。','索取区分车价、贸易条款、出港口、运费、保险和目的地费用的书面报价。运输时效和文件要求取决于承运人与目的地。','向目的国主管部门或持牌清关行核实进口资格、方向盘位置、车龄、排放、税费及上牌要求。'],
 'ru':['Это общий чек-лист для покупки подержанного автомобиля из Китая. Каждую машину, маршрут и страну назначения нужно проверять отдельно.','До оплаты подтвердите идентичность и владельца машины, наличие, год, пробег, состояние и доступные фото. При необходимости закажите независимый осмотр.','Запросите письменное предложение с отдельными суммами за автомобиль, перевозку, страховку и расходы в стране назначения. Сроки и документы зависят от маршрута и перевозчика.','Уточните возможность импорта, расположение руля, возраст, выбросы, пошлины и регистрацию у компетентного органа или лицензированного брокера.'],
 'ar':['هذه قائمة تحقق عامة لشراء سيارة مستعملة من الصين. يجب التحقق من كل سيارة ومسار ووجهة على حدة.','قبل الدفع تأكد من هوية السيارة وملكيتها وتوافرها وسنتها ومسافتها وحالتها وصورها المتاحة. اطلب فحصاً مستقلاً عند الحاجة.','اطلب عرضاً مكتوباً يفصل سعر السيارة وشرط التجارة وميناء المغادرة والشحن والتأمين ورسوم الوجهة. تعتمد المدة والمستندات على الناقل والوجهة.','تحقق من أهلية الاستيراد وجهة المقود والعمر والانبعاثات والضرائب والتسجيل لدى الجهة المختصة أو مخلص مرخص.']
}
def guide_page(lang,guide):
 if guide['slug'] in SHORT_GUIDE_TITLES:
  guide=dict(guide,titles={**guide['titles'],**SHORT_GUIDE_TITLES[guide['slug']]})
 ui=SEO_UI[lang];title=guide['titles'][lang];path=f'/guides/{guide["slug"]}/'
 paragraphs=''.join(f'<p>{esc(p)}</p>' for p in SAFE_GUIDE_COPY[lang]);desc=f'{title}. {SAFE_GUIDE_COPY[lang][0]}'[:160]
 specific=guide_content(lang,guide['slug'])
 if specific:paragraphs=specific
 if path == BUYER_PATH:
  title,desc=metadata(lang,path,title,desc)
  title=title.split(' | ')[0]
  paragraphs=buyer_content(lang)
 crumb=breadcrumbs(lang,[(T[lang]['home'],f'/{lang}/'),(ui['guides'],f'/{lang}/guides/'),(title,f'/{lang}{path}')])
 article={'@context':'https://schema.org','@type':'Article','headline':title,'dateModified':EDITED,'author':{'@type':'Organization','name':'JINBA CARS','@id':BASE+'/#organization'},'publisher':{'@type':'Organization','name':'JINBA CARS','@id':BASE+'/#organization'},'mainEntityOfPage':BASE+f'/{lang}{path}'}
 return head(lang,f'{title} | JINBA CARS',desc,path,page_type='article',extra_schema=jsonld(article))+header(lang,path)+f'''<section class="pagehead"><div class="wrap"><h1>{esc(title)}</h1><p>{esc(desc)}</p></div></section><main class="section"><article class="wrap contentpage">{crumb}<div class="articlebody">{paragraphs}</div>{model_links(lang, "buyer_guide") if path == BUYER_PATH else ""}<div class="checkpanel"><a class="btn primary" href="/{lang}/contact/">{ui['quote']} →</a></div></article></main>'''+footer(lang)
def detail(lang,v):
 # v8 规范：左右双栏。左侧主图为高清原图，主图下方横向缩略图轮播——
 # 点击缩略图直接替换左侧主图（JS setMain），禁止任何弹窗/暗色遮罩预览器。
 # 右侧参数区两列网格卡片，深色正文浅色背景。
 t=T[lang];l=L[lang];e=E[lang];name=title_for(v,lang);desc={'en':'Published vehicle listing from China. Availability, mileage, condition, ownership and export eligibility require confirmation before purchase.','zh':'中国来源车辆挂牌信息；可售情况、里程、车况、权属及出口资格须在采购前重新确认。','ru':'Объявление об автомобиле из Китая. Наличие, пробег, состояние, право собственности и возможность экспорта нужно подтвердить до покупки.','ar':'قائمة سيارة من الصين. يجب تأكيد التوافر والمسافة والحالة والملكية وأهلية التصدير قبل الشراء.'}[lang];imgs=v['photos'];main=imgs[0] if imgs else '/images/og-image.jpg'
 # 缩略图轮播仍用原图（禁 thumb/small/mini 压缩版），CSS 控制显示尺寸
 thumbs=''.join(f'<button type="button" class="thumb {"active" if i==0 else ""}" onclick="setMain(\'{esc(p)}\',this)" aria-label="{esc(name)} photo {i+1}"><img width="240" height="180" loading="lazy" decoding="async" src="{esc(p)}" alt="{esc(name)} photo {i+1}"></button>' for i,p in enumerate(imgs));pc=len(imgs)
 specs=[(t['mileage'],v['mileage']),(t['fuel'],value(lang,'fuel',v['fuel'])),(t['brand'],v['brand']),(e['stock_id'],v['stock_id']),(e['engine'],value(lang,'engine',v.get('engine',''))),(e['seats'],v.get('seats','')),(e['emission'],value(lang,'emission',v.get('emission','')))]
 # Older imports used the four-digit stock suffix as a VIN placeholder. Never present
 # it as evidence of a vehicle's identity; show this field only when six VIN chars exist.
 vin_last6=str(v.get('vin_last6','')).strip().upper()
 if v.get('vin_verified') is True and re.fullmatch(r'[A-HJ-NPR-Z0-9]{6}',vin_last6):
  specs.insert(6,(e['vin_last6'],vin_last6))
 specs=[(lb,val) for lb,val in specs if val not in ('',None)]
 fuel_schema={'纯电':'Electric','插混':'HybridEngine','混动':'HybridEngine','柴油':'Diesel','Petrol':'Gasoline'}
 schema=json.dumps({'@context':'https://schema.org','@type':'Vehicle','name':name,'description':desc,'sku':v['stock_id'],'brand':{'@type':'Brand','name':v['brand']},'model':title_for(v,'en'),'fuelType':fuel_schema.get(v.get('fuel',''),''),'vehicleTransmission':value(lang,'trans',v.get('transmission','')),'image':[BASE+x for x in imgs],'vehicleModelDate':v['year'],'mileageFromOdometer':{'@type':'QuantitativeValue','value':v.get('mileage_km',0),'unitCode':'KMT'},'itemCondition':'https://schema.org/UsedCondition','offers':{'@type':'Offer','price':v.get('price_usd',0),'priceCurrency':'USD','url':f'{BASE}/{lang}/cars/{v["id"]}/','seller':{'@type':'Organization','name':'Jinba Auto Export'}}},ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
 photo_note=e['complete'] if v.get('photo_status')=='complete' else f"{e['limited']} · {t['limited']}"
 # The listed third-party price has not been reconfirmed as a JINBA sale offer.
 schema_obj=json.loads(schema)
 schema_obj.pop('offers',None)
 schema=json.dumps(schema_obj,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
 prompts={
  'en':f"Hello JINBA CARS. I am interested in {v['stock_id']} {name}. Quantity: __. Destination port: __. Please confirm current stock, condition and FOB/CIF quote.",
  'zh':f"您好，我想咨询 {v['stock_id']} {name}。采购数量：__。目的港：__。请确认当前库存、车况及 FOB/CIF 报价。",
  'ru':f"Здравствуйте, интересует {v['stock_id']} {name}. Количество: __. Порт назначения: __. Подтвердите наличие, состояние и цену FOB/CIF.",
  'ar':f"مرحباً، أريد الاستفسار عن {v['stock_id']} {name}. الكمية: __. ميناء الوصول: __. يرجى تأكيد التوفر والحالة وسعر FOB/CIF.",
 }
 message=quote_plus(prompts[lang]);mail_subject=quote_plus(f"{v['stock_id']} {name}")
 crumb=breadcrumbs(lang,[(t['home'],f'/{lang}/'),(t['inventory'],f'/{lang}/cars/'),(name,f'/{lang}/cars/{v["id"]}/')])
 qb=f'<div class="quickbar" aria-label="Quick contact"><a class="btn primary" data-track="whatsapp" data-stock="{esc(v["stock_id"])}" href="https://wa.me/8618079089999?text={message}">{t["quote"]}</a><a class="btn" data-track="email" data-stock="{esc(v["stock_id"])}" href="mailto:jian5222@gmail.com?subject={mail_subject}">{t["email"]}</a></div>'
 _nt=name if len(name)<=58 else name[:57].rstrip()+'…';tt=f"{_nt} · {esc(v['stock_id'])}"
 # v8 详情标题：品牌 + 年份 + 排量 + 变速箱 + 版本（title 中剩余部分作版本行）
 # ⚠️ 纯电车（EV）没有变速箱，不能拼 transmission —— 否则会出现
 #    "BYD 2025 Automatic" 这种把 EV 车说成自动挡的可信度/SEO 事故
 #    （车商中文配置名里的「自动」是配置代号，经 enrich_inventory 映射成
 #     "Automatic"，但对 EV 车不成立）。EV 一律不拼变速箱。
 trans=value(lang,'trans',v.get('transmission',''));eng=v.get('engine','')
 _fuel_raw=str(v.get('fuel') or '')
 _is_ev=_fuel_raw in ('纯电','EV')
 if _is_ev:
  trans=''
 parts=[x for x in (brand_name(lang,v['brand']),str(v.get('year','')),eng,trans) if x];headline=' '.join(parts)
 _ver=name
 for _p in (v['brand'],str(v.get('year','')),eng,trans):
  if _p:_ver=re.sub(re.escape(str(_p)),'',_ver,flags=re.I).strip(' ·-')
 version=_ver or name
 price_note={'en':'Indicative listing price; request a written quote','zh':'挂牌参考价；请索取书面报价','ru':'Ориентировочная цена; запросите письменное предложение','ar':'سعر القائمة استرشادي؛ اطلب عرضاً مكتوباً'}[lang]
 # P1 库存编号直达：详情页「复制分享链接」按钮 + 可读短链 /s/<stock_id>/
 _share_txt={'en':('Copy share link','Copied!'),'zh':('复制分享链接','已复制'),'ru':('Скопировать ссылку','Скопировано'),'ar':('نسخ رابط المشاركة','تم النسخ')}[lang]
 _share_url=f'{BASE}/s/{v["stock_id"]}/'
 meta_desc=f"{v['stock_id']}: {name}. {desc}"[:160]
 result=head(lang,tt,meta_desc,f"/cars/{v['id']}/",image=main,extra_schema=f'<script type="application/ld+json">{schema}</script>')+header(lang,f"/cars/{v['id']}/")+f'''<main class="section"><div class="wrap">{crumb}<div class="detail detail-v8" style="margin-top:22px"><div class="detail-gallery"><div class="mainphoto"><img id="mainphoto" width="720" height="540" fetchpriority="high" src="{esc(main)}" alt="{esc(name)}"></div><div class="thumbs thumbs-v8">{thumbs}</div><span class="verified">✓ {pc} {t['onephoto'] if pc==1 else t['photos']}</span></div><div class="detail-info"><div class="stocktag">{esc(v['stock_id'])}</div><h1>{esc(headline)}<span class="detail-version">{esc(version)}</span></h1><div class="bigprice">{esc(v['price'])}<small>{esc(price_note)}</small></div><div class="specgrid specgrid-v8">{''.join(f'<div class="specitem"><small>{esc(label)}</small><b>{esc(val)}</b></div>' for label,val in specs)}</div><div class="notice">{photo_note}</div><h3>{t['condition']}</h3><p class="desc">{esc(desc)}</p><div class="legalnote"><p>{l['price']}</p><p>{l['availability']}</p></div><div class="actions"><a class="btn primary" data-track="whatsapp" data-stock="{esc(v["stock_id"])}" href="https://wa.me/8618079089999?text={message}">{t['quote']}</a><a class="btn" data-track="email" data-stock="{esc(v["stock_id"])}" href="mailto:jian5222@gmail.com?subject={mail_subject}">{t['email']}</a><button type="button" class="btn share-link" data-track="copyshare" data-share="{esc(_share_url)}" data-stock="{esc(v["stock_id"])}" onclick="copyShareLink(this)" title="{esc(_share_url)}">{_share_txt[0]}</button></div></div></div></div></main>'''+qb+footer(lang)
 return result.replace("</main>", "<div class=\"wrap\">"+related(lang,v["brand"],v.get("fuel",""))+"</div></main>",1)

def contact(lang):
 t=T[lang];l=L[lang];c=CONTACT_EXTRA[lang]
 wa_text=quote_plus('Hello JINBA CARS. I am looking for used vehicles or legally reusable dismantled parts. My country is: ')
 wa_link=f'https://wa.me/8618079089999?text={wa_text}'
 channel='https://whatsapp.com/channel/0029VbDdLPnHgZWjsouXpu26'
 form_messages=json.dumps({'wa':c['send_wa'],'email':c['send_email'],'open':c['open_note'],'used':c['used'],'parts':c['parts']},ensure_ascii=False).replace('</','<\\/')
 form_script='''<script>(function(){
 const form=document.getElementById('inquiry-form');
 const status=document.getElementById('inquiry-feedback');
 const messages=__MESSAGES__;
 if(!form||!status)return;
 form.addEventListener('input',function(){document.getElementById('inquiry-open').hidden=true;status.hidden=true;});
 form.addEventListener('change',function(){document.getElementById('inquiry-open').hidden=true;status.hidden=true;});
 form.addEventListener('submit',function(event){
  event.preventDefault();
  if(!form.reportValidity())return;
  const data=new FormData(form);
  const value=(key)=>String(data.get(key)||'').trim();
  const lines=[
   'Hello JINBA CARS. I am contacting you from jinbacars.com.',
   'Name: '+value('name'),
   'Email: '+value('email'),
   'Country: '+value('country'),
   'Interest: '+(value('product_interest')==='used_vehicle'?messages.used:messages.parts),
   'Requested model / part: '+value('vehicle')
  ];
  for(const [key,label] of [['company','Company'],['destination_port','Destination port'],['monthly_quantity','Monthly quantity'],['budget','Budget (USD)'],['whatsapp','WhatsApp number'],['message','Requirements']]){
   if(value(key))lines.push(label+': '+value(key));
  }
  if(data.get('whatsapp_opt_in')==='yes')lines.push('I agree that JINBA CARS may contact my provided number on WhatsApp about this inquiry and relevant availability. I can withdraw by replying STOP.');
  const text=lines.join('\\n');
  const channel=event.submitter?.value==='email'?'email':'wa';
  const url=channel==='email'
   ? 'mailto:jian5222@gmail.com?subject='+encodeURIComponent('JINBA CARS buyer inquiry')+'&body='+encodeURIComponent(text)
   : 'https://wa.me/8618079089999?text='+encodeURIComponent(text);
  const link=document.getElementById('inquiry-open');
  link.href=url;link.textContent=channel==='email'?messages.email:messages.wa;
  status.hidden=false;status.textContent=messages.open;
  link.hidden=false;link.focus();
 });
})();</script>'''.replace('__MESSAGES__',form_messages)
 contact_head=head(lang,f"{t['contact']} | Jinba Auto Export",t['ctap'],'/contact/')
 contact_head=contact_head.replace('href="/assets/design-system.css"','href="/assets/design-system.css?v=20260930"')
 return contact_head+header(lang,'/contact/')+f'''<section class="pagehead"><div class="wrap"><h1>{t['contact']}</h1><p>{t['ctap']}</p></div></section>
<main class="section"><div class="wrap contactlayout"><div class="contactbox">
<div class="contactcard"><h3>WhatsApp</h3><a href="{wa_link}">+86 180 7908 9999</a></div>
<div class="contactcard"><h3>{t['email']}</h3><a href="mailto:jian5222@gmail.com">jian5222@gmail.com</a></div>
<div class="contactcard"><h3>{t['location']}</h3><p>JINBA CARS</p></div>
<div class="contactcard"><h3>{t['quote']}</h3><a class="btn primary" href="{wa_link}">{t['whatsapp']}</a></div>
<div class="contactcard"><h3>{c['channel']}</h3><a href="{channel}" target="_blank" rel="noopener noreferrer">{c['channel']} →</a><p>{c['channel_note']}</p></div>
</div><form class="inquiry" id="inquiry-form">
<h2>{c['prepare']}</h2><div class="formgrid">
<label>{l['name']} *<input name="name" required autocomplete="name"></label>
<label>{t['email']} *<input type="email" name="email" required autocomplete="email"></label>
<label>{l['country']} *<input name="country" required autocomplete="country-name"></label>
<label>{c['company']}<input name="company" autocomplete="organization"></label>
<label>{l['port']}<input name="destination_port"></label>
<label>{c['interest']} *<select name="product_interest" required><option value="" disabled selected>{c['choose']}</option><option value="used_vehicle">{c['used']}</option><option value="reusable_dismantled_parts">{c['parts']}</option></select></label>
<label>{c['item']} *<input name="vehicle" required></label>
<label>{c['quantity']}<input type="number" min="1" name="monthly_quantity" inputmode="numeric"></label>
<label>{l['budget']}<input name="budget" inputmode="numeric"></label>
<label>{c['phone']}<input type="tel" name="whatsapp" autocomplete="tel" inputmode="tel"></label>
</div><label>{l['message']}<textarea name="message" rows="5"></textarea></label>
<label class="whatsapp-consent"><input type="checkbox" name="whatsapp_opt_in" value="yes" onchange="this.form.elements.whatsapp.required=this.checked"> <span>{c['optin']}</span></label>
<input type="hidden" name="language" value="{lang}"><input type="hidden" name="form_source" value="jinbacars-contact-{lang}">
<p class="formnote">{c['note']}</p><button class="btn primary" type="submit" name="channel" value="wa">{c['send_wa']}</button> <button class="btn" type="submit" name="channel" value="email">{c['send_email']}</button>
<p id="inquiry-feedback" role="status" aria-live="polite" hidden></p>
<p><a class="btn primary" id="inquiry-open" href="{wa_link}" target="_blank" rel="noopener noreferrer" hidden>{c['send_wa']}</a></p>
<p class="formnote">{c['no_js']} <a href="{wa_link}">WhatsApp</a> · <a href="mailto:jian5222@gmail.com">{t['email']}</a></p>
<small>{l['required']} · <a href="/{lang}/privacy/">{l['privacy']}</a></small>
</form></div></main>'''+footer(lang).replace('</body>',form_script+'</body>')
def legal(lang,kind):
 t=T[lang];l=L[lang];title=l[kind];intro=l[f'{kind}_intro'];body=l[f'{kind}_body']
 if kind=='privacy':body+=' '+PRIVACY_EXTRA[lang]+' '+CONTACT_EXTRA[lang]['privacy_wa']
 return head(lang,f"{title} | Jinba Auto Export",intro,f'/{kind}/')+header(lang,f'/{kind}/')+f'''<section class="pagehead"><div class="wrap"><h1>{title}</h1><p>{intro}</p></div></section><main class="section"><article class="wrap legalpage"><p>{body}</p><h2>{t['contact']}</h2><p><a href="mailto:jian5222@gmail.com">jian5222@gmail.com</a> · <a href="https://wa.me/8618079089999">+86 180 7908 9999</a></p><p class="legalnote">{l['price']} {l['availability']}</p></article></main>'''+footer(lang)
def admin_page():
 return '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><meta name="theme-color" content="#071827"><title>授权登录 | Jinba Auto Export</title><link rel="stylesheet" href="/assets/design-system.css"></head><body><div class="top"><div class="wrap"><span>JINBA AUTO EXPORT · PRIVATE ADMIN</span><span>GitHub 身份验证</span></div></div><header class="header"><nav class="wrap nav"><a class="brand" href="/zh/"><span class="mark">J</span><span>JINBA CARS<small>VEHICLE ADMIN</small></span></a><a class="quote" href="/zh/cars/">返回公开库存</a></nav></header><main class="section alt"><div class="wrap adminwrap"><div class="kicker">AUTHORIZED OWNER ONLY</div><h1>车辆管理授权登录</h1><p class="adminlead">后台不使用网页明文密码。请使用仓库所有者 GitHub 账号 <b>jian522</b> 登录；GitHub 将验证账号和登录安全信息，其他账号无法发布或修改车辆数据。</p><div class="adminnote"><h2>安全状态</h2><ul><li>首页和所有公开页面已移除后台入口</li><li>只有 GitHub 账号 <b>jian522</b> 的管理请求会执行</li><li>其他账号提交的管理请求会被自动拒绝并关闭</li><li>后台页面禁止搜索引擎收录和存档</li></ul><a class="btn primary" href="https://github.com/jian522/china-jinba-used-cars/issues/new/choose" rel="nofollow noopener">使用 GitHub 账号进入车辆管理 →</a></div><div class="adminnote"><h2>照片补全</h2><p>查看每台车现有照片、缺少数量和重复主图风险；可以单车上传，也可以一次批量处理最多20台。</p><div class="actions"><a href="/admin/photo-coverage/">打开照片补全清单 →</a><a class="btn primary" href="https://github.com/jian522/china-jinba-used-cars/issues/new?template=bulk-photo-import.yml" rel="nofollow noopener">批量补图 →</a></div></div></div></main></body></html>'''

def photo_dashboard(V,audit):
 summary=audit['summary'];vehicle_by_id={int(v['id']):v for v in V};items=[]
 for row in audit['vehicles']:
  if row['complete']:continue
  v=vehicle_by_id[row['id']];warning=' · 主图与车辆 '+', '.join(map(str,row['duplicate_primary_with']))+' 重复' if row['duplicate_primary_with'] else ''
  title=quote_plus(f"[更新车辆] {v['id']} {v['stock_id']} 补全照片")
  update=f"https://github.com/jian522/china-jinba-used-cars/issues/new?template=update-vehicle.yml&title={title}"
  items.append(f'''<article class="photoitem"><img loading="lazy" width="180" height="135" src="{esc(row['primary'])}" alt="{esc(v['title'])}"><div><small>{esc(v['stock_id'])} · ID {v['id']}</small><h2>{esc(v['title'])}</h2><p>现有 {row['photo_count']} 张 · 至少还需 {row['missing_to_6']} 张{esc(warning)}</p><div class="actions"><a href="/zh/cars/{v['id']}/">查看车辆</a><a class="btn primary" href="{update}" rel="nofollow noopener">上传完整照片 →</a></div></div></article>''')
 return f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><meta name="theme-color" content="#071827"><title>照片补全清单 | Jinba Auto Export</title><link rel="stylesheet" href="/assets/design-system.css"></head><body><div class="top"><div class="wrap"><span>JINBA AUTO EXPORT · PHOTO AUDIT</span><span>{audit['generated_on']}</span></div></div><header class="header"><nav class="wrap nav"><a class="brand" href="/admin/login/"><span class="mark">J</span><span>JINBA CARS<small>PHOTO COVERAGE</small></span></a><a class="quote" href="/admin/login/">返回安全入口</a></nav></header><main class="section alt"><div class="wrap adminwrap"><div class="kicker">REAL PHOTO COMPLETION</div><h1>车辆照片补全清单</h1><p class="adminlead">只上传属于同一台库存车辆、拥有商业展示权限的原始照片。系统不会用生成图、厂家图或其他车辆照片凑数。</p><div class="adminsummary"><div><b>{summary['published_vehicles']}</b><span>已发布车辆</span></div><div><b>{summary['complete_vehicles']}</b><span>完整图集</span></div><div><b>{summary['incomplete_vehicles']}</b><span>待补车辆</span></div><div><b>{summary['missing_to_6']}</b><span>至少缺少照片</span></div></div><div class="adminnote"><h2>上传标准</h2><p>每车6–9张：左前45°主图、正前、侧面、车尾、驾驶舱、后排、仪表／中控、发动机舱或充电口、后备厢。不要上传其他平台水印图片。</p><p>检测到 <b>{summary['duplicate_primary_groups']}</b> 组跨车辆重复主图，已在对应车辆下方标记，需要优先核实。</p><div class="actions"><a class="btn primary" href="https://github.com/jian522/china-jinba-used-cars/issues/new?template=bulk-photo-import.yml" rel="nofollow noopener">一次批量补图最多20台 →</a><a href="/data/photo-completion-queue.csv" download>下载车商补图清单 CSV</a></div></div><div class="photolist">{''.join(items)}</div></div></main></body></html>'''
def photo_queue_csv(V,audit):
 vehicles={int(v['id']):v for v in V};stream=io.StringIO();writer=csv.writer(stream)
 writer.writerow(['stock_id','vehicle_id','vehicle_title','current_photos','missing_to_6','duplicate_primary_with','vin_last6','supplier_source_reference','rights_confirmed'])
 for row in audit['vehicles']:
  if row['complete']:continue
  v=vehicles[row['id']]
  writer.writerow([v['stock_id'],v['id'],v['title'],row['photo_count'],row['missing_to_6'],' '.join(map(str,row['duplicate_primary_with'])),v.get('vin_last6',''),v.get('photo_source_reference',''),v.get('photo_rights','')])
 return '\ufeff'+stream.getvalue()
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
if '--contact-only' in sys.argv:
 pages=[(R/lang/'contact/index.html',contact(lang)) for lang in langs]
 pages += [(R/lang/'privacy/index.html',legal(lang,'privacy')) for lang in langs]
 for path,content in pages:
  if '--dry-run' not in sys.argv:
   path.parent.mkdir(parents=True,exist_ok=True)
   path.write_text(content,encoding='utf-8',newline='\n')
  print(('would write' if '--dry-run' in sys.argv else 'wrote'),path.relative_to(R),len(content))
 raise SystemExit(0)
V=json.loads(DATA.read_text()) if DATA.exists() else extract()
def model_pages(vehicles, preview=False):
    models=mc.groups(vehicles)
    result=[]
    for lang in langs:
        for model in models:
            path=mc.path_for(model)
            result.append(BASE+'/'+lang+path)
            page=mc.render(lang,model,models,head,header,footer,breadcrumbs,jsonld,T[lang])
            if not preview: write(R/lang/path.strip('/')/'index.html',page)
    return result

if '--models-only' in sys.argv:
    preview='--dry-run' in sys.argv
    V=sorted((v for v in V if v.get('status')=='published'),key=lambda v:-int(v['id']))
    new=model_pages(V,preview)
    for lang in langs:
        for brand in {cars[0]['brand'] for cars in mc.groups(V).values()}:
            dest=R/lang/'brands'/slugify(brand)/'index.html'
            page=brand_page(lang,brand,V)
            if not preview:write(dest,page)
    old=re.findall(r'<loc>([^<]+)</loc>',(R/'sitemap.xml').read_text('utf8'))
    assert len(old)>len(V)*4
    if not preview:write_sitemap(R,[u for u in old if '/models/' not in u]+new)
    print('model pages',len(new),'preview',preview)
    raise SystemExit(0)

# Merge the full photo index (generated by batch_photo_import.py) into the
# vehicle records so every uploaded original photo appears in the gallery.
# Only references whose file actually exists on disk are kept, so pages
# never link to a missing image.
_img_index=json.loads((R/'assets/vehicle-images.json').read_text())
for v in V:
 _disk=[p for p in _img_index.get(str(v['id']),[]) if (R/str(p).lstrip('/')).is_file()]
 if _disk:v['photos']=_disk
for v in V:
 title=v.get('title','')
 # Normalize fuel/transmission from the title only when the raw value is
 # missing, so manual/imported values are never silently overwritten.
 if not v.get('fuel'):
  if re.search(r'DM-i|增程',title,re.I):v['fuel']='PHEV'
  elif re.search(r'(^|\W)EV($|\W)|纯电',title,re.I):v['fuel']='EV'
 if not v.get('transmission'):
  if re.search(r'自动|CVT|DCT|DSG',title,re.I):v['transmission']='自动'
V=enrich_all(V)
DATA.parent.mkdir(exist_ok=True);DATA.write_text(json.dumps(V,ensure_ascii=False,indent=2)+'\n')
# Only explicitly published vehicles are exposed. IDs 1–6 remain unpublished
# because their old artwork was generated rather than original photography.
all_vehicles=V;V=[v for v in all_vehicles if v.get('status')=='published']
# 全站车辆排序：id 降序 = 新上架的排最前。
# 在数据源头统一排序，列表页 / 品牌页 / 分类页 / 市场页 / sitemap 全部受益，
# 避免逐页加排序导致漏改（新增页面默认也是新→旧）。id 随入库递增，等价于上架时间序。
# 注意：首页由末尾 rebuild_home_v7.py 独立重建并覆盖，不受此处影响。
V=sorted(V,key=lambda x:-int(x['id']))
photo_audit=build_photo_audit(R,V)
write_audit=json.dumps(photo_audit,ensure_ascii=False,indent=2)+'\n'
for l in langs:
 for v in all_vehicles:
  if v.get('status')!='published':shutil.rmtree(R/l/f'cars/{v["id"]}',ignore_errors=True)
for l in langs:
 write(R/l/'index.html',home(l,V));write(R/l/'cars/index.html',inventory(l,V));write(R/l/'about/index.html',about_page(l,V));write(R/l/'contact/index.html',contact(l));write(R/l/'privacy/index.html',legal(l,'privacy'));write(R/l/'terms/index.html',legal(l,'terms'))
 write(R/l/'markets/index.html',market_index(l));write(R/l/'brands/index.html',brand_index(l,V));write(R/l/'categories/index.html',category_index(l,V));write(R/l/'guides/index.html',guide_index(l))
 for m in MARKETS:write(R/l/f'markets/{m["slug"]}/index.html',market_page(l,m,V))
 for brand in sorted(set(v['brand'] for v in V)):write(R/l/f'brands/{slugify(brand)}/index.html',brand_page(l,brand,V))
 for slug in CATEGORY_NAMES:write(R/l/f'categories/{slug}/index.html',category_page(l,slug,V))
 for guide in GUIDES:write(R/l/f'guides/{guide["slug"]}/index.html',guide_page(l,guide))
 for v in V:write(R/l/f'cars/{v["id"]}/index.html',detail(l,v))
 for path in SEARCH_PATHS:write(R/l/path.strip('/')/'index.html',landing(l,path,V,head,header,footer,card,breadcrumbs,jsonld))
# 清理品牌/市场/分类目录残留孤儿页（改名/下架后不遗留旧页）
for l in langs:
 for d in (R/l/'brands').glob('*'):
  if d.is_dir() and d.name not in {slugify(b) for b in sorted(set(v['brand'] for v in V))}:shutil.rmtree(d,ignore_errors=True)
 for d in (R/l/'markets').glob('*'):
  if d.is_dir() and d.name not in {m['slug'] for m in MARKETS}:shutil.rmtree(d,ignore_errors=True)
 for d in (R/l/'categories').glob('*'):
  if d.is_dir() and d.name not in set(CATEGORY_NAMES):shutil.rmtree(d,ignore_errors=True)
write(R/'index.html','<!doctype html><meta charset="utf-8"><meta name="yandex-verification" content="d349dc679919fbc6"><meta http-equiv="refresh" content="0;url=/en/"><link rel="canonical" href="https://jinbacars.com/en/"><title>Jinba Auto Export</title>')
write(R/'cars/index.html','<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/en/cars/"><link rel="canonical" href="https://jinbacars.com/en/cars/">')
write(R/'admin/login/index.html',admin_page())
write(R/'admin/photo-coverage/index.html',photo_dashboard(V,photo_audit))
write(R/'data/photo-audit.json',write_audit)
write(R/'data/photo-completion-queue.csv',photo_queue_csv(V,photo_audit))
for old,target in {'about':'/en/about/','services':'/en/#process','contact':'/en/contact/'}.items():
 write(R/old/'index.html',f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={target}"><link rel="canonical" href="https://jinbacars.com{target}"><title>Jinba Auto Export</title>')
# 旧路径兼容处理（2026-09-14 改造）
# 原做法：为 1..max(id) 每号生成一个 meta refresh 桩页（347 个），Google 一律判为
# 「网页会自动重定向」并占用抓取预算。现改走 CF Pages 边缘 301（_redirects），
# 语义正确（搜索引擎直接归并权重），且线上不再存在任何桩页文件。
# 注意：published 车辆的旧链接 301 到 /en/cars/<id>/；未上架的 301 到 /en/cars/。
#
# 2026-09-14 二轮补充：GSC 报告 50 个 404，逐条归类后补全以下规则。
_car_redirects=['/cars/  /en/cars/  301',
                # /cars/<数字> 无尾斜杠变体（GSC 实测 8 个：/cars/205、/cars/88 ...）
                '/cars/:id  /en/cars/  301']
for v in V:
    _car_redirects.append(f'/cars/{v["id"]}/  /en/cars/{v["id"]}/  301')
    # P1 库存编号直达短链：客户凭 JB-11940 即可直达详情，便于 Telegram/WhatsApp 分享
    _sid=str(v.get('stock_id','')).strip()
    if _sid:
        # 仅生成 JB 编号的带/不带斜杠两条。纯数字形态由搜索框直达兜底，
        # 不占 CF Pages _redirects 2000 条上限（430 台车 × 3 条会逼近上限）。
        _car_redirects.append(f'/s/{_sid}/  /en/cars/{v["id"]}/  301')
        _car_redirects.append(f'/s/{_sid}  /en/cars/{v["id"]}/  301')
# 旧英文路径兜底（历史外链/索引残留）
_car_redirects += [
    '/cars/*  /en/cars/  301',
    '/cars  /en/cars/  301',
    # A. 旧版静态站页面（GSC 实测 5 个）
    #    /cars.html、/cars.html?brand=X、/cars-detail.html?id=N
    '/cars.html  /en/cars/  301',
    '/cars-detail.html  /en/cars/  301',
    # B. 旧筛选参数（GSC 实测 16 个）：/cars?brand=X 与 /cars/?brand=X
    #    CF Pages 的 _redirects 不按 query 匹配，/cars/ 规则已能吃掉这两类。
    #    额外用 /cars/* 覆盖 /cars 下的任意带参残留（已在下方兜底）。
    # C. 旧单数详情路径 /car/<id>/（GSC 实测 18 个，旧版是单数 car）
    #    旧 /car/8065/ 用的是 che168 老车 ID，新库 id 只有 225-344 区间，
    #    若 :id 直转 /en/cars/:id/ 会「301 到 404」断链，故统一 301 到列表页。
    '/car/:id  /en/cars/  301',
    '/car/*  /en/cars/  301',
    # E. 俄语旧路径（GSC 实报死链逐条加静态规则；不能加 /ru/cars/* 或 /ru/cars/:id/
    #    通配 —— CF redirects 命中即跳、无视静态资源，会把在售车 /ru/cars/225/ 也 301 掉）
    '/ru/cars/149/  /ru/cars/  301',
    '/ru/cars/:id  /ru/cars/  301',
    # F. 旧页面（GSC 实测 2 个）
    '/faq  /en/contact/  301',
    '/contact.html  /en/contact/  301',
    # 越界旧链接；不存在的邮件混淆路径/图片由 Pages 原生 404 处理。
    # _redirects 不支持 404/410，不能用错误状态码改写静态资源目录。
    '/inventory/*  /en/cars/  301',
]
_pages_redirect_statuses = {'200', '301', '302', '303', '307', '308'}
for _redirect in _car_redirects:
    if _redirect.rsplit(maxsplit=1)[-1] not in _pages_redirect_statuses:
        raise ValueError(f'Unsupported Cloudflare Pages redirect status: {_redirect}')
write(R/'_redirects','\n'.join(_car_redirects)+'\n')
for d in (R/'cars').iterdir():
 if d.is_dir() and d.name.isdigit():
  shutil.rmtree(d,ignore_errors=True)
for p in (R/'cars').glob('[0-9]*.html'):p.unlink()  # legacy cars/N.html stubs only; keep cars/index.html
today=date.today().isoformat()
urls=[f'{BASE}/{l}/' for l in langs]+[f'{BASE}/{l}/{p}/' for l in langs for p in ('cars','about','contact','privacy','terms','markets','brands','categories','guides')]+[f'{BASE}/{l}/markets/{m["slug"]}/' for l in langs for m in MARKETS]+[f'{BASE}/{l}/brands/{slugify(b)}/' for l in langs for b in sorted(set(v['brand'] for v in V))]+[f'{BASE}/{l}/categories/{s}/' for l in langs for s in CATEGORY_NAMES]+[f'{BASE}/{l}/guides/{g["slug"]}/' for l in langs for g in GUIDES]+[f'{BASE}/{l}/cars/{v["id"]}/' for l in langs for v in V]
image_urls=''.join(f'<url><loc>{BASE}/en/cars/{v["id"]}/</loc>'+''.join(f'<image:image><image:loc>{BASE}{p}</image:loc><image:caption>{esc(title_for(v,"en"))}</image:caption></image:image>' for p in v['photos'])+'</url>' for v in V)
write(R/'sitemap-images.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'+image_urls+'</urlset>')
feed_items=''.join(f'<item><title>{esc(title_for(v,"en"))}</title><link>{BASE}/en/cars/{v["id"]}/</link><guid>{BASE}/en/cars/{v["id"]}/</guid><description>{esc(description_for(v,"en"))}</description></item>' for v in sorted(V,key=lambda x:int(x['id']),reverse=True)[:30])
write(R/'feed.xml',f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Jinba Auto Export Inventory</title><link>{BASE}/en/cars/</link><description>Recently added used vehicles available for export from China.</description>{feed_items}</channel></rss>')
write(R/f'{INDEXNOW_KEY}.txt',INDEXNOW_KEY)
write(R/'favicon.svg','''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#f4622b"/><path d="M38 13v30c0 7-4 10-11 10-6 0-10-3-11-9l8-2c1 3 2 4 4 4 2 0 3-1 3-4V13z" fill="white"/></svg>''')
print('vehicles',len(V),'pages',len(urls))
# 首页由独立模板 rebuild_home_v7.py 生成（2026-09 深蓝+橙改版）：build_v2 的
# home() 是旧模板，会覆盖新版首页。此处自动补跑，从流程上消除模板分叉。
import subprocess as _sp, sys as _sys
_rc=_sp.run([_sys.executable,str(R/'scripts'/'rebuild_home_v7.py')],cwd=str(R)).returncode
print('homepage rebuild exit:',_rc)
if _rc != 0:
    sys.exit(_rc)

urls += [BASE+"/"+lang+path for lang in langs for path in SEARCH_PATHS]
urls += model_pages(V)
write_sitemap(R,urls)
print("search sitemap pages:",len(urls))
