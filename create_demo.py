"""Build fictional test data only. No external API or AI calls."""
import csv, pathlib
from datetime import date, timedelta
P=pathlib.Path(__file__).parent
# period, event_country, industry, company, topic, sentiment, title, description
items=[
("prior","US","Technology","Aster Compute","AI chips","positive","Aster Compute expands pilot chip production","The fictional company reports completion of a pilot manufacturing line."),
("prior","IN","Technology","Aster Compute","AI chips","neutral","Aster Compute evaluates Indian partnership","The fictional company is exploring a possible distribution agreement."),
("prior","DE","Automotive","Novara Mobility","EV batteries","positive","Novara Mobility completes battery tests","A fictional laboratory trial met its stated test targets."),
("prior","JP","Automotive","Novara Mobility","EV batteries","negative","Novara Mobility delays battery rollout","The fictional company reports a delay in its production schedule."),
("prior","GB","Finance","CedarPay","Digital payments","neutral","CedarPay publishes payment roadmap","The fictional payment provider shared its plans for the next quarter."),
("prior","IN","Finance","CedarPay","Digital payments","positive","CedarPay extends payment service","The fictional provider adds new merchants to a pilot."),
("prior","DE","Energy","Solmere Energy","Renewables","positive","Solmere Energy opens solar test facility","The fictional firm starts a small solar demonstration project."),
("prior","US","Energy","Solmere Energy","Renewables","negative","Solmere Energy reports supply delay","The fictional firm cites late deliveries of components."),
("prior","JP","Healthcare","Verdant Health","Digital health","neutral","Verdant Health schedules patient platform trial","The fictional company announces a trial schedule."),
("prior","GB","Healthcare","Verdant Health","Digital health","positive","Verdant Health completes usability study","A fictional pilot receives favorable usability feedback."),
("prior","IN","Technology","Lattice Cloud","Cloud computing","neutral","Lattice Cloud updates developer documentation","The fictional provider publishes a technical guide."),
("prior","US","Technology","Lattice Cloud","Cloud computing","negative","Lattice Cloud reports service disruption","The fictional provider reports a temporary service interruption."),
("prior","DE","Finance","Harbor Ledger","Digital payments","neutral","Harbor Ledger reviews payment standards","The fictional company begins a review of payment protocols."),
("prior","JP","Energy","Solmere Energy","Renewables","neutral","Solmere Energy releases maintenance schedule","The fictional company shares a routine maintenance calendar."),
("recent","US","Technology","Aster Compute","AI chips","positive","Aster Compute completes accelerated chip validation","The fictional manufacturer announces a successful prototype test."),
("recent","IN","Technology","Aster Compute","AI chips","positive","Aster Compute opens engineering center in India","The fictional business announces a new engineering site."),
("recent","JP","Technology","Aster Compute","AI chips","neutral","Aster Compute demonstrates processor at exhibition","The fictional company presents specifications at an exhibition."),
("recent","DE","Technology","Aster Compute","AI chips","negative","Aster Compute faces component shortages","The fictional manufacturer reports limited component availability."),
("recent","US","Technology","Aster Compute","AI chips","positive","Aster Compute signs research collaboration","The fictional company announces a prototype development agreement."),
("recent","GB","Technology","Aster Compute","AI chips","neutral","Aster Compute outlines next processor roadmap","The fictional firm describes its intended product sequence."),
("recent","IN","Technology","Aster Compute","AI chips","positive","Aster Compute ships trial developer kits","The fictional manufacturer says trial units are being delivered."),
("recent","DE","Automotive","Novara Mobility","EV batteries","negative","Novara Mobility pauses battery assembly line","A fictional inspection leads to a temporary assembly pause."),
("recent","JP","Automotive","Novara Mobility","EV batteries","positive","Novara Mobility demonstrates longer range prototype","The fictional company reports improved prototype range."),
("recent","GB","Automotive","Novara Mobility","EV batteries","negative","Novara Mobility lowers production forecast","The fictional manufacturer expects fewer units due to delays."),
("recent","IN","Automotive","Novara Mobility","EV batteries","neutral","Novara Mobility holds supplier workshop","The fictional team discusses battery sourcing at a workshop."),
("recent","IN","Finance","CedarPay","Digital payments","positive","CedarPay introduces merchant onboarding tools","The fictional payment provider releases a merchant feature."),
("recent","GB","Finance","CedarPay","Digital payments","negative","CedarPay investigates transaction errors","The fictional provider reports an investigation into payment failures."),
("recent","US","Finance","CedarPay","Digital payments","neutral","CedarPay updates transaction reporting guide","The fictional payment provider publishes revised reporting information."),
("recent","DE","Energy","Solmere Energy","Renewables","positive","Solmere Energy completes rooftop solar pilot","The fictional energy business completes a demonstration installation."),
("recent","IN","Energy","Solmere Energy","Renewables","positive","Solmere Energy adds training program","The fictional business launches solar technician training."),
("recent","JP","Energy","Solmere Energy","Renewables","negative","Solmere Energy reschedules equipment shipments","The fictional firm cites transport delays."),
("recent","US","Technology","Lattice Cloud","Cloud computing","negative","Lattice Cloud reports regional network outage","The fictional provider acknowledges temporary network failures."),
("recent","US","Technology","Lattice Cloud","Cloud computing","positive","Lattice Cloud restores regional network service","The fictional provider reports restoration following an outage."),
("recent","DE","Technology","Lattice Cloud","Cloud computing","neutral","Lattice Cloud publishes infrastructure upgrade calendar","The fictional provider releases maintenance dates."),
("recent","IN","Healthcare","Verdant Health","Digital health","positive","Verdant Health passes accessibility review","The fictional platform meets stated accessibility criteria."),
("recent","GB","Healthcare","Verdant Health","Digital health","negative","Verdant Health postpones software pilot","The fictional health-tech company says its pilot will start later."),
("recent","JP","Healthcare","Verdant Health","Digital health","neutral","Verdant Health updates trial protocol","The fictional team revises the trial documentation."),
("recent","DE","Finance","Harbor Ledger","Digital payments","positive","Harbor Ledger completes transaction capacity trial","The fictional payment system meets its capacity target."),
("recent","US","Finance","Harbor Ledger","Digital payments","neutral","Harbor Ledger opens payments consultation","The fictional business seeks feedback on a proposed feature."),
("recent","IN","Energy","Solmere Energy","Renewables","positive","Solmere Energy commissions storage demonstration","The fictional company starts a battery storage test site.")
]
raw=[]; labels=[]
for i,(period,country,industry,company,topic,sent,title,desc) in enumerate(items,1):
    d=date(2026,12,4 if period=="prior" else 11)+timedelta(days=((i-1) if period=="prior" else (i-15))%7)
    url=f"https://publisher-{(i-1)%5+1}.example.com/articles/{i:03}"
    raw.append(dict(record_id=f"r{i:03}",provider=["mock_api_a","mock_api_b","mock_rss"][i%3],publisher=f"Mock Publisher {(i-1)%5+1}",source_country=["GB","US","IN","JP","DE"][(i-1)%5],published_at=f"{d}T10:00:00Z",language="en",title=title,description=desc,url=url))
    labels.append(dict(url=url,event_country=country,industry=industry,company=company,topic=topic,sentiment=sent,label_origin="synthetic_fixture"))
for k,i in enumerate([0,2,5,10,14,15,17,22,28,31],41):
    dup=raw[i].copy();dup.update(record_id=f"r{k:03}",provider="mock_api_repeat",url=dup["url"]+"?utm_source=demo");raw.append(dup)
bad=raw[0].copy();bad.update(record_id="r051",title="",url="https://invalid.example.com/no-title");raw.append(bad)
bad=raw[1].copy();bad.update(record_id="r052",published_at="unknown",url="https://invalid.example.com/no-date");raw.append(bad)
for fn,rows in [("raw_articles.csv",raw),("demo_annotations.csv",labels)]:
    with (P/fn).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
