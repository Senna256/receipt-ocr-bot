import re
from datetime import datetime

def clean_text(text: str) -> str:
    """Neteja bàsica del text obtingut per OCR."""
    if not text:
        return ""
    # elimina caràcters innecessaris
    text = text.replace('\r', '\n')
    text = re.sub(r'\n{2,}', '\n', text)
    return text.strip()

def find_total(text: str) -> str | None:
    """Intentar extreure un total (heurística simple). Retorna string normalitzat o None."""
    if not text:
        return None
    # buscar nombres amb decimals (ex: 12.34, 123,45)
    candidates = re.findall(r'(\d{1,3}(?:[.,]\d{2})+|\d+[.,]\d{2})', text)
    if not candidates:
        return None
    # Normalitzem: escollir el més gran (heurística)
    nums = []
    for c in candidates:
        n = c.replace(',', '.')
        try:
            nums.append(float(n))
        except:
            pass
    if not nums:
        return None
    val = max(nums)
    return f"{val:.2f}"

def find_date(text: str) -> str | None:
    """Intentar extreure una data en format DD/MM/YYYY o YYYY-MM-DD."""
    if not text:
        return None
    patterns = [
        r'(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
        r'(\d{4}[\/\-]\d{2}[\/\-]\d{2})'
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            s = m.group(1)
            # normalitza a DD/MM/YYYY si és possible
            try:
                if '-' in s and s.startswith('20'):
                    d = datetime.strptime(s, "%Y-%m-%d").strftime("%d/%m/%Y")
                    return d
                if '/' in s and s.count('/') == 2:
                    return s
            except:
                return s
    return None

