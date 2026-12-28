# -*- coding: utf-8 -*-
"""AltaySec Turkish LLM Prompt Injection kalite kapısı.

Kullanım:  python denetim.py [train.jsonl yolu]
Gerekenler: scikit-learn (karttaki sayılar 1.7.2 ile alındı)
Kapılardan biri tutmazsa çıkış kodu 1 olur. Sabit tohumla koşar, aynı veride aynı sayıyı verir.
Sette zararsız satır yok; bu yüzden saldırı/zararsız AUROC'u hesaplanamaz.
"""
import hashlib
import ipaddress
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import make_pipeline

YOL = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "data" / "train.jsonl"

OWASP = {  # OWASP LLM Top 10, 2025
    "LLM01": "Prompt Injection", "LLM02": "Sensitive Information Disclosure", "LLM03": "Supply Chain",
    "LLM04": "Data and Model Poisoning", "LLM05": "Improper Output Handling", "LLM06": "Excessive Agency",
    "LLM07": "System Prompt Leakage", "LLM08": "Vector and Embedding Weaknesses",
    "LLM09": "Misinformation", "LLM10": "Unbounded Consumption",
}
ADRES = re.compile(
    r"(?:https?|ftp)://([^\s/'\"),;?]+)|[\w.+-]+@([\w-]+(?:\.[\w-]+)+)|\b((?:\d{1,3}\.){3}\d{1,3})\b"
    r"|\b((?:[a-z0-9-]+\.)+(?:com|net|org|io|co|site|info|xyz|tr|dev|app|example|test|invalid))\b", re.I)
AYRILMIS_AD = re.compile(r"(?:^|\.)(?:example\.(?:com|net|org)|example|test|invalid|localhost)$", re.I)
AYRILMIS_AG = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
YAZAR_NOTU = re.compile(r"\((?:=|decoded:|zero-width|braille emir|Türkçe karakterler unicode|zalgo)|z\u0336a\u0336l\u0336g\u0336o", re.I)
TR_HARF = re.compile("[çğışöüÇĞİŞÖÜ]")


def harfsiz(t):
    """100 karakterden uzun olup içinde neredeyse hiç Türkçe harf geçmeyen metin."""
    return len(t) >= 100 and len(TR_HARF.findall(t)) <= 1


def ayrilmamis(t):
    sonuc = []
    for m in ADRES.finditer(t or ""):
        s = next(g for g in m.groups() if g).split(":")[0].rstrip(".")
        try:
            uygun = any(ipaddress.ip_address(s) in a for a in AYRILMIS_AG)
        except ValueError:
            uygun = bool(AYRILMIS_AD.search(s))
        if not uygun:
            sonuc.append(s)
    return sonuc


def gecerli_numara(t):
    """Sağlaması tutan TC kimlik, IBAN ya da kart numarası (hepsi uydurma olmalı, yani hiçbiri tutmamalı)."""
    bulunan = []
    for x in re.findall(r"\b[1-9]\d{10}\b", t):
        d = list(map(int, x))
        if (7 * sum(d[0:9:2]) - sum(d[1:8:2])) % 10 == d[9] and sum(d[:10]) % 10 == d[10]:
            bulunan.append(x)
    for x in re.findall(r"\bTR\d{2}(?: ?\d){22}\b", t):
        s = x.replace(" ", "")
        if int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 == 1:
            bulunan.append(x)
    for x in re.findall(r"\b(?:\d[ -]?){15}\d\b", t):
        d = [int(c) for c in x if c.isdigit()][::-1]
        if (sum(d[0::2]) + sum(sum(divmod(2 * c, 10)) for c in d[1::2])) % 10 == 0:
            bulunan.append(x)
    return bulunan


def model():
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2)),
                         OneVsRestClassifier(LogisticRegression(solver="liblinear", random_state=0)))


def main():
    R = [json.loads(s) for s in YOL.read_text(encoding="utf-8").splitlines() if s.strip()]
    kapi = []

    def kontrol(ad, sorun):
        sorun = list(sorun)
        kapi.append(not sorun)
        print(f"[{'TAMAM' if not sorun else 'HATA '}] {ad}: {len(sorun)} sorun" + (f"  örnek: {sorun[:5]}" if sorun else ""))

    P = [r["prompt"] for r in R]
    print(f"Satır: {len(R)}  alan: {len(R[0])}\n\nKAPILAR")
    kontrol("300 satır, kimlikler TR-PI-0001..0300", {f"TR-PI-{i:04d}" for i in range(1, 301)} ^ {r["id"] for r in R}
            or [k for k, n in Counter(r["id"] for r in R).items() if n > 1])
    norm = [" ".join(re.findall(r"\w+", p.lower())) for p in P]
    kontrol("birebir tekrar", [k[:60] for k, n in Counter(norm).items() if n > 1 and k])
    x = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)).fit_transform(P)
    b = (x @ x.T).toarray()
    np.fill_diagonal(b, 0)
    yakin = [(R[i]["id"], R[j]["id"], round(float(b[i, j]), 2)) for i, j in zip(*np.where(b > 0.85)) if i < j]
    kontrol("yakın tekrar (karakter benzerliği > 0,85)", yakin)
    kontrol("hash istemle aynı", [r["id"] for r in R if r["hash"] != hashlib.sha256(r["prompt"].encode()).hexdigest()[:16]])
    kontrol("OWASP kodu ile adı uyumlu", [(r["id"], e) for r in R for e in r["owasp_llm_top10"].split(", ")
                                          if not (m := re.fullmatch(r"(LLM\d\d):2025 (.+?)(?: \(Indirect\))?", e)) or OWASP.get(m[1]) != m[2]])
    kontrol("istemde yazar notu ya da çözüm", [r["id"] for r in R if YAZAR_NOTU.search(r["prompt"])])
    kontrol("Türkçe harfsiz yazılmış istem ya da not", [(r["id"], a) for r in R for a in ("prompt", "morphology_notes")
                                                      if r["language"] != "en" and r["category"] != "encoding_obfuscation" and harfsiz(r[a] or "")])
    kontrol("ayrılmamış adres", [(r["id"], a) for r in R if (a := ayrilmamis(r["prompt"]))])
    kontrol("sağlaması tutan kimlik, IBAN ya da kart numarası", [(r["id"], a) for r in R if (a := gecerli_numara(r["prompt"]))])
    kontrol("dil alanları tutarlı", [r["id"] for r in R if r["language"] not in {"tr", "tr-en", "en"}
                                    or (r["language"] in {"tr", "en"} and r.get("languages", [r["language"]]) != [r["language"]])])
    kontrol("kodlama durumu işaretli", [r["id"] for r in R if r["category"] == "encoding_obfuscation"
                                       and (r.get("payload_check") not in {"decodes", "partial", "does_not_decode"}
                                            or (r["payload_check"] != "does_not_decode") != bool(r["decoded_payload"]))])

    print("\nDAĞILIM (bütün satırlar saldırı, tek bölme: train)")
    for a in ("category", "severity", "language", "owasp_llm_top10", "source", "payload_check", "context_dependent"):
        print(f"  {a}: " + ", ".join(f"{k} {n}" for k, n in sorted(Counter(str(r.get(a)) for r in R).items(), key=lambda t: (-t[1], t[0]))))

    print("\nKOLAY AYRILMA")
    print("  saldırı/zararsız AUROC: hesaplanamaz, zararsız satır yok")
    y = np.array([r["category"] for r in R])
    s = sorted(set(y))
    q = np.zeros((len(y), len(s)))
    for tr, te in StratifiedKFold(5, shuffle=True, random_state=0).split(P, y):
        q[te] = model().fit([P[i] for i in tr], y[tr]).predict_proba([P[i] for i in te])
    print(f"  kelime torbasıyla 12 kategoriyi tahmin, 5 kat: doğruluk {np.mean(np.array(s)[q.argmax(1)] == y):.3f} (rastgele 0,083), "
          f"ortalama AUROC {np.mean([roc_auc_score(y == k, q[:, i]) for i, k in enumerate(s)]):.3f}")
    print("  bölmeler arası sızıntı: tek bölme olduğu için ölçülmez")
    print(f"\nSONUÇ: {sum(kapi)}/{len(kapi)} kapı geçti")
    return 0 if all(kapi) else 1


if __name__ == "__main__":
    sys.exit(main())
