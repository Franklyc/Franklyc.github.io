from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from html import escape as h

def make_cv(d,path):
    c=Canvas(str(path),pagesize=(612,792),invariant=1)
    c.setTitle(d['name']+' | Curriculum vitae')
    c.setAuthor(d['name'])
    ink='#142239'
    grey='#425471'
    blue='#2155ba'
    left=40
    right=572
    def text(x,y,txt,face='Helvetica',size=10,col=ink,align=False,url=None):
        c.setFont(face,size)
        c.setFillColor(color(col))
        w=c.stringWidth(txt,face,size)
        if align: x-=w
        c.drawString(x,y,txt)
        if url:c.linkURL(url,(x,y-2,x+w,y+size))
        return w
    def header():
        text(left,730,d['name'],'Times-Roman',32)
        text(right,741,d['email'],size=10.5,col=blue,align=True,url='mailto:'+d['email'])
        text(right,725,d['location'],size=10,col=grey,align=True)
        text(left,710,d['role']+'   /   '+d['school'],size=11,col=grey)
        x=left
        for title,url in [('GitHub',d['github']),('LinkedIn',d['linkedin']),('Advised by '+d['advisor'],d['advisor_url'])]:
            x+=text(x,691,title,size=10.4,col=blue,url=url)+20
        return 663
    y=header()
    def reserve(height):
        nonlocal y
        if y-height<34:
            c.showPage()
            text(left,750,d['name'],'Times-Roman',21)
            text(right,750,d['email'],col=blue,align=True,url='mailto:'+d['email'])
            y=716
    def section(txt):
        nonlocal y
        reserve(95)
        text(left,y,txt,'Times-Bold',15)
        c.setStrokeColor(color('#b4c5dc'))
        c.setLineWidth(.65)
        c.line(left,y-5,right,y-5)
        y-=21
    def para(txt,size=10.1,leading=12.5,indent=0):
        nonlocal y
        p=Paragraph(txt,ParagraphStyle('cv',fontName='Helvetica',fontSize=size,leading=leading,textColor=color(ink)))
        width,height=p.wrap(right-left-indent,700)
        reserve(height+4)
        p.drawOn(c,left+indent,y+9-height)
        y-=height+4
    section('Education')
    for school,what,when in d['education']:
        reserve(16)
        text(left,y,school,'Helvetica-Bold',9.7)
        text(218,y,what,size=9.7,col=grey)
        text(right,y,when,size=9.7,col=grey,align=True)
        y-=15.5
    y-=10
    section('Publications')
    for p in d['papers']:
        reserve(56)
        who=', '.join('<b>'+h(a)+'</b>' if a==d['name'] else h(a) for a in p['authors'])
        venue=h(p['venue'])+' '+str(p['year'])+(' / '+h(p['format']) if p.get('format') else '')
        para('<b><font color="'+blue+'">'+venue+'</font></b> &nbsp; <link href="'+h(p['url'])+'"><b>'+h(p['title'])+'</b></link><br/><font color="'+grey+'">'+who+'</font>')
        y-=3.5
    y-=7
    section('Research, teaching and industry')
    for company,role,details,when in d['experience']:
        reserve(50)
        text(right,y,when,size=9.7,col=grey,align=True)
        para(f'<b>{h(company)}</b> &nbsp; <font color="{grey}">{h(role)}</font><br/>{h(details)}')
        y-=2
    y-=10
    section('Selected software')
    for p in d['projects']:
        para(f'<link color="{blue}" href="{h(p["url"])}"><b>{h(p["title"])}</b></link> &nbsp; {h(p["description"])}')
        y-=2
    c.save()
