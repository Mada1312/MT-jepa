import sys,os
from pathlib import Path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from summary import overview,seed_page,quality
from details import profile,shortpaths,verification
from metrics import *
def scope():
    dev=load('dev.json');fin=load('final.json')
    warm=len(all_rows)-len(measured)
    s0=len(seeds)
    cpu=load('machine.json')['cpu'].split(':')[-1].strip()
    keys=['original_bfs','fast_bfs','frozen','hybrid']
    bill=sum(sum(float(x[k+'_full']) for k in keys) for x in all_rows)
    return 'طريقة القياس وحدود الاستنتاج',(
       p('اعتماد المالك السابق يخص مسائل الاستلزام والبرامج محدودة الحالات بالذراع D، للأعماق المختبرة حتى ٣٢ وإخفاء حتى ٩٩٪ بالتعريف الجديد. بقيت الأوزان ونصوص التأهيل السابقة مجمّدة. لم يبدأ أي تدريب أو نشر أو تعديل في MADA SI أو Native 1B أو MC14.')+
       h('مجموعتان جديدتان لاختيار التنفيذ وقياسه')+
       p('استُخدم مولّد البوابة نفسه ببذرتَي '+num(dev['seed'])+' و'+num(fin['seed'])+'، مع استبعاد '+num(dev['excluded'])+' ثم '+num(fin['excluded'])+' بصمة سابقة. استُبدلت عند التوليد '+num(dev['duplicates'])+' و'+num(fin['duplicates'])+' من الأزواج على الترتيب وفق شرط التصادم السابق. لم تُحذف أي حالة نتيجة خطأ في الإجابة. قد تتشابه أشكال الاستدلال الفرعية.')+
       p('جرى تجميد مصدر القياس والأوزان قبل تشغيل مجموعة الأداء الأخيرة. قُفلت كل دفعة قبل إدخالها إلى Lean بصورة مستقلة، دون تغذية راجعة. جرى العدّ من الملفات بعد انتهاء الجولات. هذا اختبار أداء على حالات متقاربة البنية، ولا تمنح نتائجه تأهيلًا إضافيًا أو ضمانًا لصحة أي مدخل مستقبلي.')+
       h('الجهاز والتوقيت')+
       p('عملت كل المسارات في جلسة واحدة على '+num(cpu)+' بحدّ خيط حسابي واحد لكل عملية. أُسنِدت خمس مجموعات بذور متزامنة إلى أنوية افتراضية منفصلة. بقي كل زوج على النواة نفسها، ونُوّع ترتيب التنفيذ ببذرة ثابتة. قد يؤثر تقاسم المضيف على التوقيت. لا تتوفر بصمة عتاد تثبت أنه المضيف الفيزيائي نفسه الذي استُخدم تاريخيًا.')+
       p('لكل بذرة '+num(warm//s0)+' جولات إحماء و'+num(len(measured)//s0)+' مقاسة. تبدأ العملية من جديد في كل تشغيل. يشمل الإحماء حالة النظام والقرص، ولا يفترض بقاء عملية خدمة حيّة. بلغ مجموع زمن المعالج للاستدعاءات الكاملة في التجربة المضبوطة مع الإحماء '+num(bill,3)+' ثانية. حُسب الجزء المشترك مرة واحدة. استُخدمت الأرباع بالاستيفاء الخطي الشامل.')+
       h('ملاحظات المراجعة المستقلة')+
       p('راجع وكيل مستقل الكود المجمّد. يقتصر القارئ على تسلسل حقول V3 القياسي ومدخلاته المضبوطة. قد يتوقف ناقل التحقق مع فهرس غير صالح صادر عن مصدر خارجي. لا تعزل مراقبة Python التعليمات الأصلية المكتوبة بلغة C++. لم يُختبر تشغيل حي أو تعميم على ملفات JSON اعتباطية.')+
       box('توقف العمل عند بوابة المعالج. يمكن إعادة العدّ دون تشغيل النماذج بأمر '+num('bash reproduce.sh')+' من المجلد المستخرج. لا يحتاج العد إلى أداة Lean أو اتصال شبكي.'))
def main():
    root=Path('output/JEPA-GLN-V3-CPU-Report-AR')
    css=Path('doc/report.css').read_text()
    body='<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>JEPA-GLN V3 • تكلفة المعالج</title><style>'+css+'</style><body>'
    pages=[overview,quality,seed_page,profile,shortpaths,verification,scope]
    for i,presenter in enumerate(pages):
        title,content=presenter()
        body+='<section><header>JEPA–GLN &nbsp; / &nbsp; V3 D &nbsp; &nbsp; · &nbsp; &nbsp; CPU &nbsp; / &nbsp; SHADOW ONLY</header>'
        body+=f'<h1>{title}</h1>{content}<footer>CPU &nbsp; / &nbsp; V3 D &nbsp; · &nbsp; {i+1:02} &nbsp; / &nbsp; {len(pages):02}</footer></section>'
    body+='</body></html>'
    root.with_suffix('.html').write_text(body)
    if len(sys.argv)>1:
        sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
        from weasyprint import HTML
        doc=HTML(string=body).render()
        doc.write_pdf(root.with_suffix('.pdf'))
        print('pages',len(doc.pages))
if __name__=='__main__':main()
