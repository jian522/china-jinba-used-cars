from search_landing import wa_url, esc, collection_schema

# Inventory labels are the exact values in vehicles.json.
MODELS = {
    '海鸥': ('BYD Seagull', 'ev'),
    '元PLUS': ('BYD Yuan Plus', 'ev'),
    '海豚': ('BYD Dolphin', 'ev'),
    '哈弗H6': ('Haval H6', 'suv'),
    '哈弗大狗': ('Haval Dargo', 'suv'),
    '坦克300': ('Tank 300', 'suv'),
    '星越L': ('Geely Monjaro', 'suv'),
}
COPY = {
'en': ('Used {} from China', 'Compare by model', 'Compare {} listings from {} by mileage. Open a stock number for photos and specifications. Confirm availability before ordering.', 'Ask for a battery health report and a photo of the charging port. Compare the connector with your local charging equipment.', 'Check the exact trim and drivetrain. Ask for underbody photos and a service history for the engine and transmission.', 'Request a quote', 'Year', 'Mileage', 'Stock ID', 'For a shipping quote, include the destination port and quantity.'),
'zh': ('中国二手{}出口选车', '按车型比较', '对比{}（{} 年款）的行驶里程。点击库存号查看照片和配置，订购前请先确认可售情况。', '请索取动力电池健康报告和充电接口照片，核对当地充电设备是否适配。', '请核实具体配置和驱动方式，索取底盘照片、发动机及变速箱保养记录。', '询价', '年款', '里程', '库存号', '询问运费时请注明目的港和采购数量。'),
'ru': ('{} с пробегом из Китая', 'Сравнить модели', 'Сравните пробег автомобилей {} за {} гг. Нажмите на номер лота для просмотра фото и характеристик. Уточните наличие перед заказом.', 'Запросите отчёт о состоянии батареи и фото зарядного разъёма. Проверьте совместимость с местными зарядными станциями.', 'Уточните комплектацию и тип привода. Запросите фото днища и историю обслуживания двигателя и коробки передач.', 'Запросить цену', 'Год', 'Пробег', 'Лот', 'Для расчёта доставки укажите порт назначения и количество машин.'),
'ar': ('{} مستعملة من الصين', 'مقارنة الطرازات', 'قارن المسافة المقطوعة لسيارات {} من موديلات {}. اضغط على رقم السيارة لمشاهدة الصور والمواصفات وتأكد من التوفر قبل الطلب.', 'اطلب تقرير صحة البطارية وصورة لمنفذ الشحن وتحقق من توافقه مع محطات الشحن المحلية.', 'تحقق من الفئة ونظام الدفع واطلب صوراً للهيكل السفلي وسجل صيانة المحرك وناقل الحركة.', 'اطلب عرض سعر', 'السنة', 'المسافة', 'رقم السيارة', 'اذكر ميناء الوصول وعدد السيارات لحساب تكلفة الشحن.')
}

def groups(vehicles):
    result = {}
    for model, (name, kind) in MODELS.items():
        unique = {}
        for car in vehicles:
            if car['model'] == model and car['status'] == 'published':
                unique.setdefault(car.get('source') or car['stock_id'], car)
        if len(unique) >= 2:
            result[model] = sorted(unique.values(), key=lambda c: (int(c['mileage_km']), -int(c['year'])))
    return result

def path_for(model):
    return '/models/' + MODELS[model][0].lower().replace(' ', '-') + '/'

def links(lang, models, brand=None, exclude=None):
    items = []
    for model, cars in models.items():
        if model == exclude or (brand and cars[0]['brand'] != brand):
            continue
        label = model if lang == 'zh' else MODELS[model][0]
        items.append(f'<a class="btn" href="/{lang}{path_for(model)}">{esc(label)}</a>')
    if not items:
        return ''
    return f'<section><h2>{COPY[lang][1]}</h2><div class="actions" style="display:flex;flex-wrap:wrap;gap:10px;margin-block:16px">{"".join(items)}</div></section>'

def render(lang, model, models, head, header, footer, breadcrumbs, jsonld, labels):
    cars = models[model]
    name, kind = MODELS[model]
    if lang == 'zh':
        name = model
    path = path_for(model)
    p, _, intro, ev, suv, ask, year, km, stock, shipping = COPY[lang]
    title = p.format(name)
    years = sorted({int(c['year']) for c in cars})
    desc = intro.format(name, '–'.join(map(str, sorted({years[0],years[-1]}))))
    crumb = breadcrumbs(lang, [(labels['home'], f'/{lang}/'), (labels['inventory'], f'/{lang}/cars/'), (name, f'/{lang}{path}')])
    schema = jsonld(collection_schema(lang, path, title, cars))
    start = head(lang, title + ' | JINBA CARS', desc, path, image=cars[0]['photos'][0], extra_schema=schema) + header(lang,path)
    rows = []
    for c in cars:
        sid = esc(c['stock_id'])
        link = esc(wa_url(lang, name, c['stock_id']))
        rows.append(f"""<tr data-year="{int(c['year'])}" data-km="{int(c['mileage_km'])}"><td><a href="/{lang}/cars/{c['id']}/"><bdi>{sid}</bdi></a></td><td>{int(c['year'])}</td><td><bdi>{int(c['mileage_km']):,} km</bdi></td><td><a data-track="whatsapp" data-topic="{path.split('/')[2]}" href="{link}">{ask}</a></td></tr>""")
    grid = ''.join(f"""<a class="card" href="/{lang}/cars/{c['id']}/"><div class="photo"><img loading="lazy" width="720" height="540" src="{esc(c['photos'][0])}" alt="{esc(c['title_i18n'][lang])}"></div><div class="body"><h3>{esc(c['title_i18n'][lang])}</h3><div class="meta"><bdi>{esc(c['stock_id'])} · {int(c['mileage_km']):,} km</bdi></div></div></a>""" for c in cars)
    all_label={'en':'All','zh':'全部','ar':'الكل','ru':'Все'}[lang]
    options=''.join(f'<option>{y}</option>' for y in reversed(years))
    limits=''.join(f'<option value="{m}">≤ {m:,} km</option>' for m in (10000,30000,50000,80000,100000))
    controls=f'<div id="model-filters" hidden><label>{year} <select><option value="">{all_label}</option>{options}</select></label> &nbsp; <label>{km} <select><option value="">{all_label}</option>{limits}</select></label> &nbsp; <output aria-live="polite"></output></div>'
    script="""<script>
    (() => {
      const box=document.querySelector('#model-filters');
      const [year,km]=box.querySelectorAll('select');
      const rows=document.querySelectorAll('.model-list tbody tr');
      const cards=document.querySelectorAll('#model-grid .card');
      function update(){
        let count=0;
        rows.forEach((row,i)=>{
          const show=(!year.value||row.dataset.year===year.value)&&(!km.value||Number(row.dataset.km)<=Number(km.value));
          row.hidden=cards[i].hidden=!show;
          if(show) count++;
        });
        box.querySelector('output').textContent=count+' / '+rows.length;
      }
      box.hidden=false;
      box.addEventListener('change', update);
      update();
    })();
    </script>"""
    return start + f"""<section class="pagehead"><div class="wrap"><h1>{title}</h1><p>{desc}</p></div></section>
    <main class="section"><div class="wrap">{crumb}
    <style>#model-grid [hidden],.model-list [hidden]{{display:none!important}}#model-filters select{{padding:8px;border:1px solid #abbacd;border-radius:6px;font:inherit}}.model-list{{border-collapse:collapse;width:100%;text-align:start}}.model-list :is(th,td){{text-align:start;padding:10px 5px;border-bottom:1px solid #dde3eb}}.model-list a{{color:#164e89;text-decoration:underline}}@media(max-width:500px){{.model-list{{font-size:13px}}}}</style>
    <p>{ev if kind=='ev' else suv} {shipping}</p>{controls}
    <div style="overflow:auto;margin-block:20px"><table class="model-list"><thead><tr><th>{stock}</th><th>{year}</th><th>{km}</th><th>WhatsApp</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
    <div id="model-grid" class="grid">{grid}</div>{script}{links(lang,models,exclude=model)}</div></main>""" + footer(lang)
