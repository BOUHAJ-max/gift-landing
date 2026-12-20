#!/usr/bin/env python3
"""Build Bouhaj Store product pages (/matjar/<slug>/) from products.json.

    python3 tools/matjar/build.py

Template parts: _head.html, _foot.html, _script.html (same folder).
Writes: matjar/<slug>/index.html for every product, and matjar/assets/catalog.js
(used by the store home and the "more products" block).
"""
import json, html, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "matjar"

SITE = {
    "sheetUrl": "https://script.google.com/macros/s/AKfycbwi3-6a24i4xl1mtEeyAqoZ9Maifs71V0mSAWwrEYSLpnPXQL3pWch044vZC7E8fvmp/exec",
    "whatsapp": "212618439834",
    "phone": "0618439834",
    "email": "",
    "pixelId": "1143718545031365",
    "currency": "درهم",
}

E = lambda s: html.escape(str(s), quote=True)
ic = lambda name: f'<svg class="i"><use href="#i-{name}"/></svg>'


def body(p):
    chips = "".join(f'<span class="chip {c[0]}">{ic(c[1])} {E(c[2])}</span>' for c in p["chips"])
    tags = "".join(f'<span class="tag {t[0]}">{ic(t[1])} {E(t[2])}</span>' for t in p["tags"])
    feats = "".join(f'<div class="feat rv"><div class="ic">{ic(f[0])}</div><b>{E(f[1])}</b><p>{E(f[2])}</p></div>' for f in p["feats"])
    uses = "".join(
        f'<figure data-i="{i}" class="rv"><div class="ph"><img src="../media/{u[0]}.webp" alt="{E(u[1])}" loading="lazy" width="1000" height="1000"></div>'
        f'<figcaption>{ic("check")}<span>{E(u[1])}</span></figcaption></figure>'
        for i, u in enumerate(p["uses"]))
    steps = "".join(f'<div class="step rv"><span class="n">{i+1}</span><div><b>{E(s[0])}</b><p>{E(s[1])}</p></div></div>' for i, s in enumerate(p["steps"]))
    box = "".join(f'<li>{ic(b[0])}{E(b[1])}<span class="q">×{b[2]}</span></li>' for b in p["box"])
    specs = "".join(f'<tr><td>{E(k)}</td><td>{E(v)}</td></tr>' for k, v in p["specs"])
    faq = "".join(f'<details class="rv"><summary>{E(q)}{ic("chev")}</summary><p>{E(a)}</p></details>' for q, a in p["faq"])
    alert = f'<section class="sec"><div class="alert red rv">{ic("alert")}<div><b>{E(p["alert"][0])}</b> {E(p["alert"][1])}</div></div></section>' if p.get("alert") else ""
    usesSec = f'''
  <section class="sec">
    <div class="sec-h rv"><h2>{E(p.get("usesTitle", "شوف التفاصيل"))}</h2></div>
    <div class="mosaic{" n4" if len(p["uses"]) == 4 else ""}" id="mosaic">{uses}</div>
  </section>''' if p["uses"] else ""
    return f'''
<main class="wrap">
  <nav class="crumbs" aria-label="مسار التصفح">
    <a href="../">{ic("home")}</a>{ic("left")}
    <a href="../#{p["cat"]}">{E(p["catName"])}</a>{ic("left")}
    <span>{E(p["short"])}</span>
  </nav>

  <section class="pd">
    <div class="card gal">
      <div class="stage">
        <div class="badge-tl">{chips}</div>
        <div class="slides" id="slides"></div>
        <button class="nav-b prev" id="gPrev" aria-label="السابقة">{ic("right")}</button>
        <button class="nav-b next" id="gNext" aria-label="التالية">{ic("left")}</button>
        <div class="count" id="gCount">1 / 1</div>
      </div>
      <div class="dots" id="dots"></div>
      <div class="thumbs" id="thumbs"></div>
    </div>

    <div class="card info">
      <div class="tags"><span class="tag">{ic("check")} متوفر فالمخزون</span>{tags}</div>
      <h1 class="t">{E(p["h1"])}</h1>
      <p class="sub">{E(p["sub"])}</p>
      <div class="pricebox">
        <div>
          <div class="price"><b id="pPrice">{p["price1"]}</b><span>درهم</span></div>
          <div class="per" id="pPer">للقطعة الواحدة</div>
        </div>
        <div class="shipfree">{ic("truck")} التوصيل مجاني</div>
      </div>
      <div class="offers" id="offers" role="radiogroup" aria-label="اختر العرض"></div>
      <div class="cta-row">
        <a class="btn btn-buy w100" href="#order" id="ctaMain">{ic("bag")} اطلب دابا — الدفع عند الاستلام</a>
        <a class="btn btn-wa w100" id="ctaWa" href="#" target="_blank" rel="noopener">{ic("wa")} اطلب عبر واتساب</a>
      </div>
      <div class="trust">
        <div>{ic("cash")}الدفع عند الاستلام</div>
        <div>{ic("truck")}توصيل مجاني</div>
        <div>{ic("phone")}كنتصلو بيك نأكدو</div>
        <div>{ic("shield")}ما تخلص حتى تستلم</div>
      </div>
      <div class="alert green">{ic("clock")}<div>من بعد ما تسجل الطلب، فريقنا كيتصل بيك باش يأكد معاك العنوان قبل الإرسال.</div></div>
    </div>
  </section>

  <section class="sec">
    <div class="sec-h rv"><h2>{E(p.get("featsTitle", "علاش غادي يعجبك؟"))}</h2></div>
    <div class="feats">{feats}</div>
  </section>
{usesSec}

  <section class="sec">
    <div class="sec-h rv"><h2>{E(p.get("stepsTitle", "كيفاش كيخدم؟"))}</h2></div>
    <div class="steps">{steps}</div>
  </section>

  <section class="sec two">
    <div class="card pad rv"><div class="sec-h"><h2>شنو كاين فالعلبة</h2></div><ul class="box-list">{box}</ul></div>
    <div class="card pad rv"><div class="sec-h"><h2>المواصفات</h2></div><table class="spec">{specs}</table></div>
  </section>
{alert}

  <section class="sec" id="order">
    <div class="sec-h rv"><h2>عمّر المعلومات ديالك — والدفع عند الاستلام</h2></div>
    <div class="order">
      <form class="card pad" id="form" novalidate>
        <div class="f"><label for="fname">الاسم الكامل</label><div class="in">{ic("user")}<input id="fname" name="name" autocomplete="name" required placeholder="مثال: فاطمة الزهراء"></div><div class="err">{ic("alert")}<span>كتب سميتك عافاك</span></div></div>
        <div class="f"><label for="fphone">رقم الهاتف</label><div class="in">{ic("phone")}<input id="fphone" name="phone" type="tel" inputmode="tel" autocomplete="tel" dir="ltr" required placeholder="06 XX XX XX XX"></div><div class="err">{ic("alert")}<span>الرقم خاصو يكون 10 أرقام ويبدا بـ 05 أو 06 أو 07</span></div></div>
        <div class="f"><label for="fcity">المدينة</label><div class="in">{ic("pin")}<input id="fcity" name="city" list="cities" autocomplete="address-level2" required placeholder="مثال: الدار البيضاء"></div><div class="err">{ic("alert")}<span>كتب المدينة ديالك</span></div></div>
        <datalist id="cities"></datalist>
        <div class="f"><label for="faddr">العنوان</label><div class="in">{ic("home")}<input id="faddr" name="address" autocomplete="street-address" required placeholder="الحي، الزنقة، رقم الدار"></div><div class="err">{ic("alert")}<span>كتب العنوان باش يوصلك الطلب</span></div></div>
        <div class="f"><label>الكمية</label><div class="qty"><button type="button" id="qMinus" aria-label="نقص">−</button><output id="qOut">1</output><button type="button" id="qPlus" aria-label="زيد">+</button></div></div>
        <input class="hp" tabindex="-1" autocomplete="off" name="website" id="fweb" aria-hidden="true">
        <button class="btn btn-buy w100" id="submit" type="submit">{ic("check")} <span>تأكيد الطلب</span></button>
        <div class="secure">{ic("lock")} معلوماتك كتستعمل غير باش نوصلو ليك الطلب</div>
      </form>
      <aside class="card pad summary rv">
        <div class="sec-h"><h2>ملخص الطلب</h2></div>
        <div style="display:flex;gap:12px;align-items:center;margin-bottom:10px">
          <img src="../media/{p["thumb"]}.webp" alt="" width="64" height="64" style="border-radius:10px;width:64px;height:64px;object-fit:cover">
          <div><b>{E(p["short"])}</b><div style="color:var(--mute);font-size:13px" id="sumQ">الكمية: 1</div></div>
        </div>
        <div class="line"><span>المجموع الفرعي</span><span id="sumSub">{p["price1"]} درهم</span></div>
        <div class="line"><span>التوصيل</span><span class="free">مجاني</span></div>
        <div class="line" id="sumSaveRow" style="display:none"><span>وفّرتي</span><span class="free" id="sumSave"></span></div>
        <div class="line tot"><span>المجموع</span><b id="sumTot">{p["price1"]} درهم</b></div>
        <div class="alert green" style="margin-top:12px">{ic("cash")}<div>كتخلص غير ملي توصلك السلعة لعند الباب.</div></div>
      </aside>
    </div>
  </section>

  <section class="sec faq">
    <div class="sec-h rv"><h2>أسئلة كتتعاود</h2></div>
    <details class="rv"><summary>كيفاش كنخلص؟{ic("chev")}</summary><p>الدفع عند الاستلام: كتخلص للموزع نقداً ملي توصلك السلعة. ما كاين لا بطاقة بنكية لا تحويل.</p></details>
    <details class="rv"><summary>شحال كياخد التوصيل؟{ic("chev")}</summary><p>من بعد ما نأكدو معاك الطلب فالتيليفون، كنرسلوه مباشرة. المدة كتختلف حسب المدينة، والموزع كيتصل بيك قبل ما يجي.</p></details>
    <details class="rv"><summary>واش التوصيل مجاني؟{ic("chev")}</summary><p>إيه، التوصيل مجاني لجميع المدن. الثمن اللي كتشوف هو اللي غادي تخلص.</p></details>
    {faq}
    <details class="rv"><summary>نقدر نطلب أكثر من وحدة؟{ic("chev")}</summary><p>طبعاً. عرض جوج قطع بـ {p["price2"]} درهم بدل {2*p["price1"]}.</p></details>
  </section>

  <section class="sec">
    <div class="sec-h rv"><h2>منتجات أخرى فالمتجر</h2><a href="../" style="color:var(--deal);font-weight:700;font-size:14px">شوف الكل</a></div>
    <div class="more" id="more"></div>
  </section>
</main>
'''


def page(p, head, foot, script):
    save = 2 * p["price1"] - p["price2"]
    cfg = dict(SITE)
    cfg.update({
        "slug": p["slug"], "sku": p["sku"], "product": p["short"], "unit": p["price1"],
        "imgs": p["imgs"], "thumb": p["thumb"],
        "offers": [
            {"qty": 1, "price": p["price1"], "label": "قطعة وحدة", "note": p.get("note1", "تجربة أولى")},
            {"qty": 2, "price": p["price2"], "label": "جوج قطع", "note": p.get("note2", "وحدة ليك ووحدة هدية"),
             "ribbon": f"أفضل قيمة — وفّر {save} درهم"},
        ],
    })
    h = (head.replace("{{TITLE}}", E(f'{p["short"]} — متجر بوهاج | الدفع عند الاستلام'))
             .replace("{{DESC}}", E(f'{p["short"]}: {p["desc"]} قطعة بـ {p["price1"]} درهم وجوج بـ {p["price2"]} درهم. التوصيل مجاني والدفع عند الاستلام.'))
             .replace("{{OGTITLE}}", E(f'{p["short"]} — متجر بوهاج'))
             .replace("{{IMG0}}", p["imgs"][0])
             .replace("{{TOPMSG}}", E(f'عرض خاص: جوج قطع بـ {p["price2"]} درهم فقط')))
    s = script.replace("{{CONFIG}}", json.dumps(cfg, ensure_ascii=False))
    return h + "\n" + body(p) + "\n" + foot + '\n<script src="../assets/catalog.js"></script>\n' + s


def main():
    head = (HERE / "_head.html").read_text(encoding="utf-8")
    foot = (HERE / "_foot.html").read_text(encoding="utf-8")
    script = (HERE / "_script.html").read_text(encoding="utf-8")
    data = json.loads((HERE / "products.json").read_text(encoding="utf-8"))
    for p in data["products"]:
        for n in set(p["imgs"] + [u[0] for u in p["uses"]] + [p["thumb"]]):
            assert (OUT / "media" / f"{n}.webp").exists(), f"missing image {n} for {p['slug']}"
        d = OUT / p["slug"]; d.mkdir(exist_ok=True)
        (d / "index.html").write_text(page(p, head, foot, script), encoding="utf-8")
        print("built", p["slug"])
    cat = [{"slug": p["slug"], "name": p["card"], "img": p["thumb"], "price": p["price1"], "price2": p["price2"],
            "cat": p["cat"], "badge": p.get("badge", f'جوج بـ {p["price2"]}')} for p in data["products"]]
    (OUT / "assets" / "catalog.js").write_text(
        "/* generated by tools/matjar/build.py */\nwindow.CATALOG = " + json.dumps(cat, ensure_ascii=False, indent=1) +
        ";\nwindow.CATS = " + json.dumps(data["cats"], ensure_ascii=False) + ";\n", encoding="utf-8")
    print("catalog:", len(cat))


if __name__ == "__main__":
    main()
