"""The fact store: a plain question gets the fact that answers it, with its source and its page.

Every step, pitfall and check of the grid lessons, every operation's boundary line, every "what makes it read" line
of a style, and the graph's checks, formats and models are entries of ``docs/index/facts.jsonl``, written at build
time by ``docs/index/build_facts.py`` with the questions a maker would ask for each (``asks``). This module ranks
them for a question with no model: Okapi BM25 over each entry's words, its entry's names and its asks, each word
reduced to a stem and to its concept in ``docs/index/fact-words.json`` (the other words, in English and fourteen
languages, a maker says for the same thing). A question that names a project type, a style, a system or an
operation lifts that entry's facts.

Matching by meaning plugs in at one place: ``SEMANTIC``. When a trained model is installed it is a callable
``(question, candidates) -> scores`` (one float per candidate, higher is closer), and its scores join the word
ranking by reciprocal rank over the first ``POOL`` candidates. The engine works without it.
"""
from __future__ import annotations

import functools
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

HERE = Path(__file__).resolve().parent
FACTS = "docs/index/facts.jsonl"
WORDS = "docs/index/fact-words.json"
#: Facts the answer carries beside its page results.
SHOWN = 3
#: The longest source passage an answer carries, in characters: short enough to act on; the page holds the rest.
PASSAGE = 300
#: Candidates a second ranking (``SEMANTIC``) looks at.
POOL = 20
#: Below this share of the best possible score for the question's own words, no fact is shown.
FLOOR = 0.12
K1, B = 1.2, 0.75
RRF_K = 60
#: Weight of each field of an entry.
#: ``asks`` are the questions written for this one fact; ``shared`` the asks its entry's other facts carry too
#: (a rule ask such as "what goes wrong with anime"), which name the entry but tell its facts apart by nothing.
FIELDS = {"text": 1.0, "entry": 1.6, "asks": 1.6, "shared": 0.7, "listed": 0.25}
#: Fields whose words count each time they occur; the others count each word once.
COUNTED = frozenset({"text", "asks"})
#: What a question asks for, read from its own words in any of the twelve languages: a question that asks what goes
#: wrong lifts pitfalls, one that asks for a limit lifts limits, and so on. Each cue is a regular expression over the
#: casefolded question; latin cues start at a word start. A fact of a kind the question asks for is lifted by ``KIND_LIFT``.
KIND_CUES: dict[tuple[str, ...], tuple[str, ...]] = {
    ("pitfall",): (r"\bwrong", r"\bmistake", r"\bpitfall", r"\bavoid", r"\bproblem", r"\bfails?\b", r"\bbreaks?\b",
                   r"\btrap", r"\berror", r"\berreur", r"\bpiège", r"\bfehler", r"\bvermeid", r"\berro\b",
                   r"\berrore", r"\bevit", r"\bошибк", r"\bпроблем", r"\bизбег", r"\blỗi", r"\btránh",
                   r"\bkesalahan", r"\bmasalah", r"\bhindari", r"\bproblema", r"\bprobl[eè]me",
                   "问题", "错误", "避免", "出错", "失败", "坑", "問題", "失敗", "間違", "避け", "문제", "실수", "피해야"),
    ("limit",): (r"\blimit", r"\bmaxim", r"\bat most\b", r"\bhow (?:long|big|many|large)\b", r"\bcap\b", r"\bl[ií]mit",
                 r"\bmáxim", r"\bgrenze", r"\bhöchst", r"\bпредел", r"\bмаксим", r"\bgiới hạn", r"\btối đa",
                 r"\bbatas", r"\bmaksimal", "上限", "最大", "最多", "限制", "最长", "最長", "制限", "최대", "제한", "한도"),
    ("check",): (r"\bcheck", r"\bverif", r"\bpass(?:es)?\b", r"\bthreshold", r"\bprove", r"\bvérifi", r"\bseuil",
                 r"\bprüf", r"\bschwell", r"\bcomprob", r"\bumbral", r"\bverific", r"\bsoglia", r"\bпровер",
                 r"\bпорог", r"\bkiểm tra", r"\bngưỡng", r"\bperiksa", r"\bambang", "检查", "验证", "阈值", "合格",
                 "检测", "确认", "確認", "検証", "閾値", "합격", "검사", "검증", "임계"),
    ("bad",): (r"\bnot (?:good )?for\b", r"\bbad at\b", r"\bnot (?:use|pick|choose)", r"\bwhen not\b", r"\bnot a fit",
               r"\bshould(?:n't| not) use", "不适合", "不该用", "不能用", "向かない", "適さない", "맞지 않", r"\bno sirve",
               r"\bno (?:es )?adecuad", r"\bpas adapté", r"\bnicht geeignet", r"\bnão serve", r"\bnon adatt",
               r"\bне подход", r"\bkhông phù hợp", r"\btidak cocok"),
    ("model",): (r"\bmodels?\b", r"\bnewest\b", r"\blatest\b", r"\bmodèle", r"\bmodell", r"\bmodelo", r"\bmodello",
                 r"\bмодел", r"\bmô hình", "模型", "モデル", "모델"),
    ("toolkit",): (r"\blibrar", r"\brepo", r"\bopen[- ]source", r"\bscript\b", r"\bbibliot", r"\bbiblioth",
                   r"\bбиблиотек", r"\bскрипт", r"\bthư viện", r"\bpustaka", "库", "开源", "脚本", "ライブラリ",
                   "スクリプト", "라이브러리", "스크립트"),
    ("review",): (r"\bvs\.?\b", r"\bversus\b", r"\balternatives?\b", r"\bcompared? (?:to|with)\b", r"\bbetter than\b",
                   r"\binstead of\b", r"\balternativ", r"\bau lieu de\b", r"\ben lugar de\b", r"\bвместо\b",
                   r"\bthay thế\b", "替代", "对比", "比较", "代わり", "比較", "대안", "비교"),
    ("step", "procedure"): (r"\bsteps?\b", r"\bset (?:it )?up\b", r"\bsetup\b", r"\bworkflow", r"\bin what order\b", r"\bpasos?\b",
                 r"\bétapes?\b", r"\bschritte?\b", r"\bpassos?\b", r"\bpassaggi", r"\bшаг", r"\bbước",
                 r"\blangkah", "步骤", "流程", "设置", "配置", "手順", "設定", "단계", "설정", "절차"),
    ("choice",): (r"\bwhich (?:tool|op|operation)", r"\bwhat (?:tool|op|operation)", r"\bqu[eé] (?:herramienta|operaci)",
                   r"\bquel(?:le)? (?:outil|opération)", r"\bwelche[sn]? (?:werkzeug|operation)", r"\bqual (?:ferramenta|operação)",
                   r"\bquale (?:strumento|operazione)", r"\bкак(?:ой|ую) (?:инструмент|операци)", r"\bcông cụ nào",
                   r"\bthao tác nào", r"\b(?:alat|operasi) apa", "哪个工具", "什么工具", "哪个操作", "什么操作", "用哪个",
                   "どの操作", "どのツール", "어떤 도구", "어떤 작업"),
    ("merge", "branch", "world"): (r"\bmerg", r"\bbranch", r"\bworld tree\b", r"\bversions?\b", r"\bfusion",
                                    r"\bfusionn", r"\bzusammenf", r"\bслия", r"\bветк", "合并", "分支", "版本",
                                    "マージ", "ブランチ", "병합", "브랜치"),
    ("format",): (r"\bformat", r"\bcodec", r"\bcontainer", r"\bfile type", r"\bформат", r"\bđịnh dạng", "格式",
                  "编码", "编解码", "フォーマット", "形式", "コーデック", "포맷", "형식", "코덱"),
}
KIND_LIFT = 1.2
#: Lift of the facts of an entry (a style, project type, system or operation) the question names.
ENTRY_LIFT = 1.25
#: Whether an unknown latin question word may meet an indexed word by its first letters (``Facts.cognate``).
COGNATES = True
_KIND_CUES = [(kinds, re.compile("|".join(cues))) for kinds, cues in KIND_CUES.items()]


def asked_kinds(question: str) -> set[str]:
    """The kinds of fact ``question`` asks for, from its own words; empty when it names none."""
    text = unicodedata.normalize("NFKC", question).casefold()
    return {kind for kinds, cue in _KIND_CUES if cue.search(text) for kind in kinds}


#: The hook for a trained matcher: ``(question, candidates) -> scores``. ``None`` means words only.
SEMANTIC: Callable[[str, Sequence[Mapping[str, Any]]], Sequence[float]] | None = None

_LATIN = re.compile(r"[^\W\d_]+|\d+(?:[.,]\d+)?", re.UNICODE)
_CJK = re.compile(r"[㐀-鿿぀-ヿ가-힯]+")
_STOP = frozenset("""a an and are as at be by can do does did for from get give how i in into is it its make me my
of on one or the to with that this not no than then when each per so but if all any their them they there which
while who what where about after before more most only own same such too very via up out over also use used using
should would could will shall may might must i'm im we our you your should need want like get got have has had
been being am was were just really so much many some thing things kind way ways""".split())
#: Function words of the other languages a question may come in; they carry no concept.
_STOP |= frozenset("""el la los las un una unos de del en con por para que qué cómo como es son y o lo se mi
mis le les des du et ou pour avec sur dans est sont une quel quelle quels quelles comment faut il je ce cette der
die das ein eine einen und oder mit für von zu im ist sind wie was welche welcher ich man bei auf o os um uma
das dos na no nos em com é são qual quais il gli di da nel nella per che cosa sono è и в на с по для как что
какой какие ли от до это я мне или не у к the và của cho có là những các một trong với được khi thì này nào
bao để làm sao không yang dan di ke dari untuk dengan apa bagaimana ini itu ada atau saya
uno una uno al lo gli dei delle della dello degli alla alle ai cui ma se si ci ne mio mia esiste esistono c'è far fare
fa ho hai ha può posso devo dovrei serve quale quali quando dove perché molto più già solo anche come
hay existe puedo debo debería tengo tiene sus muy más ya también cuál cuáles cuándo dónde porque sin
au aux ces mon ma mes ton son sa ses leur y a il-y existe puis dois devrais peut faut plus très déjà aussi quand où
pourquoi sans je-dois einen einem eines dem den des gibt es kann muss soll sollte welches wann wo warum sehr mehr
schon auch ohne ao aos à às pelo pela meu minha posso devo deveria existe há tem muito mais já também quando onde
porque sem есть можно нужно ли бы же мой моя мои какую каком чем где когда почему очень более уже также без
những nên cần có thể tôi mình vào ra rất hơn đã cũng khi đâu tại vì apakah bisa harus perlu sudah juga kapan
mana mengapa tanpa""".split())
_STOP_CJK = frozenset("怎么 什么 哪个 哪些 如何 应该 可以 需要 是否 为什么 怎样 多少 一个 这个 那个 时候 我的 我们 "
                      "どう 何を どの ですか ますか 어떻게 무엇 어떤 하나요 인가요".split())
_PARTICLES = frozenset("的了吗呢吧是在和与或把被要会能就都也还得地着过么の は が を に で と も へ や 은 는 이 가 을 를 에 의 도 로".replace(" ", ""))
#: Letters a word's start keeps when neither it nor its stem is a known word: inflected forms meet their stem.
PREFIX = 5
_ACCENTS = str.maketrans("áàâäãåéèêëíìîïóòôöõúùûüñçœæßı", "aaaaaaeeeeiiiiooooouuuuncoesi")


def _plain(word: str) -> str:
    """A latin word without its diacritics (Vietnamese, French, Spanish...): both sides of a match read it so."""
    if word.isascii():
        return word
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c)).translate(_ACCENTS)


def _stem(word: str) -> str:
    for end, keep in (("ies", "y"), ("sses", "ss"), ("ing", ""), ("edly", ""), ("ed", ""), ("es", ""), ("s", "")):
        if word.endswith(end) and len(word) - len(end) >= 3 and not word.endswith("ss" if end == "s" else "\0"):
            return word[: len(word) - len(end)] + keep
    return word


class Words:
    """Each word a maker may say, in any of the listed languages, to its concept: one English stem."""

    def __init__(self, groups: Iterable[Mapping[str, Any]] = ()) -> None:
        self.latin: dict[str, str] = {}
        self.phrases: dict[tuple[str, ...], str] = {}
        self.cjk: dict[str, str] = {}
        self.prefix: dict[str, str] = {}
        groups = list(groups)
        for group in groups:  # a word's own concept first: a synonym never takes a word that heads its own group
            head = _stem(str(group["w"]).casefold())
            self.latin.setdefault(head, head)
        for group in groups:
            head = _stem(str(group["w"]).casefold())
            for lang, said in group.items():
                if lang == "w":
                    continue
                for term in said or ():
                    term = unicodedata.normalize("NFKC", str(term)).casefold().strip()
                    if not term:
                        continue
                    if _CJK.fullmatch(term.replace(" ", "")):
                        self.cjk.setdefault(term.replace(" ", ""), head)
                        continue
                    parts = tuple(_stem(_plain(p)) for p in _LATIN.findall(term))
                    if len(parts) == 1:
                        self.latin.setdefault(parts[0], head)
                        if len(parts[0]) >= PREFIX + 1:
                            self.prefix.setdefault(parts[0][:PREFIX], head)
                    elif parts:
                        self.phrases.setdefault(parts, head)
        self.longest = max((len(t) for t in self.cjk), default=1)

    def concepts(self, text: str) -> list[str]:
        """The concepts of a text: latin words stemmed and mapped, phrases joined, CJK runs read longest first."""
        text = unicodedata.normalize("NFKC", text).casefold()
        out: list[str] = []
        latin = [_stem(_plain(w)) for w in _LATIN.findall(_CJK.sub(" ", text))]
        i = 0
        while i < len(latin):
            for n in (3, 2):
                key = tuple(latin[i:i + n])
                if len(key) == n and key in self.phrases:
                    out.append(self.phrases[key])
                    i += n
                    break
            else:
                word = latin[i]
                if word not in _STOP and len(word) > 1:
                    found = self.latin.get(word)
                    if found is None and len(word) > PREFIX:
                        found = self.prefix.get(word[:PREFIX])
                    out.append(found or word)
                i += 1
        for run in _CJK.findall(text):
            start = 0
            while start < len(run):
                hit = next((run[start:start + n] for n in range(min(self.longest, len(run) - start), 0, -1)
                            if run[start:start + n] in self.cjk), None)
                if hit:
                    out.append(self.cjk[hit])
                    start += len(hit)
                else:
                    pair = run[start:start + 2]
                    if start + 1 < len(run) and pair not in _STOP_CJK and not (set(pair) & _PARTICLES):
                        out.append(pair)
                    start += 1
        return out


def _entry_words(fact: Mapping[str, Any]) -> str:
    return " ".join([str(fact.get("entry_name") or ""), *map(str, fact.get("aliases") or ())])


class Facts:
    """The fact entries and their word index."""

    def __init__(self, facts: Sequence[Mapping[str, Any]], words: Words,
                 entry_names: Mapping[str, Sequence[str]] | None = None) -> None:
        self.facts = list(facts)
        self.words = words
        self.by_id = {f["id"]: i for i, f in enumerate(self.facts)}
        self.by_entry: dict[str, list[int]] = defaultdict(list)
        self.docs: list[Counter[str]] = []
        names = entry_names or {}
        asked: Counter[tuple[str, str]] = Counter(
            (str(f.get("entry", "")), ask) for f in self.facts for ask in set(f.get("asks") or ()))
        for i, fact in enumerate(self.facts):
            self.by_entry[str(fact.get("entry", ""))].append(i)
            doc: Counter[str] = Counter()
            listed = str(fact.get("listed") or "")
            text = str(fact.get("text", ""))
            fields = {"text": text.replace(listed, " ") if listed else text, "listed": listed,
                      "entry": " ".join([_entry_words(fact), *names.get(str(fact.get("entry", "")), ())]),
                      "asks": " ".join(a for a in fact.get("asks") or () if asked[(fact.get("entry", ""), a)] == 1),
                      "shared": " ".join(a for a in fact.get("asks") or () if asked[(fact.get("entry", ""), a)] > 1)}
            for field, text in fields.items():
                for concept in words.concepts(text) if field in COUNTED else set(words.concepts(text)):
                    doc[concept] += FIELDS[field]
            self.docs.append(doc)
        self.length = [sum(d.values()) for d in self.docs]
        self.mean = sum(self.length) / max(1, len(self.length))
        df: Counter[str] = Counter()
        for doc in self.docs:
            df.update(doc.keys())
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}
        #: An unknown latin word of a question meets the commonest indexed word sharing its first ``PREFIX`` letters:
        #: cognates across languages ("anima", "animación", "animate") and inflections the stemmer misses.
        self.cognate: dict[str, str] = {}
        for t, c in sorted(df.items(), key=lambda tc: (-tc[1], tc[0])):
            if len(t) >= PREFIX and t.isascii() and t.isalpha():
                self.cognate.setdefault(t[:PREFIX], t)
        self.postings: dict[str, list[int]] = defaultdict(list)
        for i, doc in enumerate(self.docs):
            for t in doc:
                self.postings[t].append(i)

    def _bm25(self, terms: Sequence[str]) -> dict[int, float]:
        scores: dict[int, float] = defaultdict(float)
        known = {t for t in set(terms) if self.idf.get(t)}
        for term in known:
            idf = self.idf[term]
            for i in self.postings[term]:
                tf = self.docs[i][term]
                scores[i] += idf * tf * (K1 + 1) / (tf + K1 * (1 - B + B * self.length[i] / self.mean))
        return scores

    def find(self, question: str, entries: Iterable[str] = (), limit: int = SHOWN) -> list[dict[str, Any]]:
        """The facts that answer ``question``, best first; ``entries`` (ids such as ``style:anime``) the question
        named, whose facts rank first among near ties. Empty when nothing clears the floor."""
        terms = [t if t in self.idf or not COGNATES or len(t) < PREFIX or not _plain(t).isascii()
                 else self.cognate.get(_plain(t)[:PREFIX], t) for t in self.words.concepts(question)]
        if not terms:
            return []
        scores = self._bm25(terms)
        if not scores:
            return []
        best_possible = sum(self.idf.get(t, 0.0) for t in set(terms)) * (K1 + 1) / (1 + K1 * (1 - B))
        named = {i for e in entries for i in self.by_entry.get(e, ())}
        kinds = asked_kinds(question)
        lift = ENTRY_LIFT

        def lifted(i: int) -> float:
            return (scores[i] * (lift if i in named else 1.0)
                    * (KIND_LIFT if self.facts[i].get("kind") in kinds else 1.0))
        ranked = sorted(scores, key=lambda i: (-lifted(i), self.facts[i]["id"]))
        if SEMANTIC is not None:
            pool = ranked[:POOL]
            sims = list(SEMANTIC(question, [self.facts[i] for i in pool]))
            by_sim = sorted(range(len(pool)), key=lambda k: -sims[k])
            fused = {pool[k]: 1 / (RRF_K + r) for r, k in enumerate(range(len(pool)), 1)}
            for r, k in enumerate(by_sim, 1):
                fused[pool[k]] += 1 / (RRF_K + r)
            ranked = sorted(pool, key=lambda i: -fused[i]) + ranked[POOL:]
        top = ranked[0]
        if best_possible and scores[top] / best_possible < FLOOR:
            return []
        return [shown(self.facts[i]) for i in ranked[:limit]]


def shown(fact: Mapping[str, Any]) -> dict[str, Any]:
    """A fact as the answer carries it: the fact itself, its kind, its page and its source with the passage."""
    source = {k: v for k, v in (fact.get("source") or {}).items() if v}
    if len(source.get("passage", "")) > PASSAGE:
        source["passage"] = source["passage"][:PASSAGE].rsplit(" ", 1)[0] + " …"
    said = fact["text"] if len(fact["text"]) <= 2 * PASSAGE else fact["text"][:2 * PASSAGE].rsplit(" ", 1)[0] + " …"
    out = {"id": fact["id"], "fact": said, "kind": fact["kind"], "page": fact.get("page", ""),
           "source": source}
    if fact.get("published"):
        out["published"] = fact["published"]
    return out


@functools.lru_cache(maxsize=4)
def load(top: str) -> Facts | None:
    """The fact store under ``top`` (the folder holding ``docs/``), or ``None`` for an install without one."""
    base = Path(top)
    try:
        rows = [json.loads(line) for line in (base / FACTS).read_text(encoding="utf-8").splitlines() if line]
    except OSError:
        return None
    try:
        groups = json.loads((base / WORDS).read_text(encoding="utf-8"))["groups"]
    except (OSError, ValueError, KeyError):
        groups = []
    names: dict[str, list[str]] = {}
    try:
        lexicon = json.loads((base / "docs/index/lexicon.json").read_text(encoding="utf-8"))["groups"]
        grid = json.loads((base / "docs/index/grid.json").read_text(encoding="utf-8"))
        ids = {row["name"]: f"project:{row['slug']}" for row in grid["rows"]}
        ids |= {col["name"]: f"style:{col['slug']}" for col in grid["columns"]}
        for group in lexicon:
            key = ids.get(group.get("is", ""))
            if key:
                names.setdefault(key, []).extend(group.get("said") or ())
    except (OSError, ValueError, KeyError):
        pass
    try:
        zh = json.loads((base / "docs/index/page-asks.json").read_text(encoding="utf-8")).get("names_zh") or {}
        grid_rows = [*grid["rows"], *json.loads((base / "docs/index/grid2.json").read_text(encoding="utf-8"))["rows"]]
        skills = {f"skill:{row['skill']}": f"project:{row['slug']}" for row in grid_rows}
        for key, said in zh.items():
            side, _, name = key.partition(":")
            entry = skills.get(key) or {"style": f"style:{name}", "system": f"column:{name}"}.get(side)
            if entry:
                names.setdefault(entry, []).extend(said)
    except (OSError, ValueError, AttributeError, KeyError, NameError):
        pass
    return Facts(rows, Words(groups), names)
