"""The engine's own guides, served by the engine: ``VERBS`` holds one row per route (``verbs.Verb``), and
``service.table()`` joins them after the library's, so an agent that has only the address and a key can read the same
skills, documents and examples the public repository holds.

| Route | Answer |
| --- | --- |
| ``GET /render/docs?kind=&q=`` | ``{schema, start_here, index, guides: [{kind, path, title, description}]}`` |
| ``GET /render/docs/get?path=`` | ``{schema, path, media_type, bytes, sha256, text, files}`` |

The list is the committed map ``docs/index/index.json`` (``docs/index/build_index.py``, which a contract test holds
equal to the tree), and only a file that map names is ever read: every document, every file of a skill or an example,
the start pages and the two files of the map itself. Paths are engine-relative, as in the map, in both layouts (the
engine folder itself, and the public repository, whose ``docs``, ``skills``, ``examples`` and top pages sit above
``render/``). Any tenant key may read, nothing is metered, and no file changes while a process runs, so each one is
read from disk once. A guide's own page (a document, a ``SKILL.md``, an example's README) also names its other files,
so the list stays short. An install without the files (an incomplete install) answers ``DOCS_NOT_INSTALLED``.

Nothing here needs an engine: a host that holds the same source (the Studio Runtime) reads ``GUIDES`` itself.
"""
from __future__ import annotations

import functools
import hashlib
import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from pathlib import Path, PurePosixPath
from typing import Any

from . import knowledge_facts, knowledge_index
from .protocol import RenderRefusal
from .verbs import Verb, arguments

INDEX = "docs/index/index.json"
MAP = "docs/index/llms.txt"
#: What ``docs_get`` answers with no path: the short map under 8 KB (``build_index.render_map``).
SHORT_MAP = "docs/index/llms-map.txt"
#: The knowledge graph (``docs/index/build_graph.py``): typed nodes and edges, and a page per node.
GRAPH = "docs/graph/graph.json"
#: The project grid: every project type and style by name, for a request the search matched to neither.
GRID = "docs/index/grid.json"
GRID2 = "docs/index/grid2.json"
PIPELINE_POINTERS = "docs/index/pipeline-pointers.json"
PIPELINES = "docs/index/pipelines.jsonl"
GRID2_ROUTES = GRID2.replace("grid2.json", "grid2-routes.jsonl")
KINDS = ("doc", "skill", "example", "node")
#: Words too common to rank a guide by.
STOPWORDS = frozenset("a an and are as at be by can do for from get give how i in into is it its make me my of on one "
                      "or so that the their them then this to use want we what when with without you your".split())
CANDIDATES = 8
#: Words of a brief that asks for a replacement: what to use instead of a named thing.
#: The share of a brief's word weight that its best row must hold to answer it at all; set on the dev probes (the
#: largest floor that drops no answerable one), never on the held-out set.
FLOOR = 0.24
#: With a floor, a brief at least this share of whose words (and at least two) no row uses at all is answered with
#: nothing; one typo or rare word in a short query is not enough.
UNKNOWN = 0.15
#: An engine guide's score weight against a graph node's: a skill or document is the curated route for a task.
GUIDE_WEIGHT = 1.4
#: How strongly a row's length divides its score (0 none, 1 in proportion).
LENGTH = 0.5
#: What a word found only in a row's secondary text (an operation's full guidance) counts against one in its title or
#: description: it can match and it counts toward the floor, but it does not make the row longer.
MORE = 0.5
REPLACING = ("instead replace replacement alternative avoid without cannot paid proprietary closed licence license "
             "deprecated superseded successor fork migrate")
#: Engine-relative folders and files the public repository keeps at its top, beside ``render/``: the one statement of
#: that layout in Python (``docs/index/build_index.py`` and ``live/build_static_bundle.py`` read it; the export's
#: ``TOP`` map in ``live/export_repository.sh`` places them, with its own renames).
TOP_FOLDERS = ("docs", "skills", "examples")
TOP_FILES = ("README.md", "CONTRIBUTING.md", "THIRD_PARTY_NOTICES.md", "LICENSE", "SECURITY.md", "CODE_OF_CONDUCT.md")
MEDIA_TYPES = {".md": "text/markdown", ".json": "application/json", ".html": "text/html", ".css": "text/css",
               ".js": "text/javascript", ".mjs": "text/javascript", ".svg": "image/svg+xml", ".csv": "text/csv",
               ".vtt": "text/vtt", ".py": "text/x-python"}


# The work being made and the need to return to it are independent clues.
# A multi-step project adds a reading. It never supplies permission to write.
_PROJECT_WORK = re.compile(
    r"\b(?:videos?|films?|footage|shots?|episodes?|productions?|storyboards?|renders?|clips?|animat(?:e|ed|ion|ions)|"
    r"simulat(?:ed|ions?)|robot models?|scenes?|cartoons?|rough cuts?|approved edits?|video edits?|narration|caption timings?|clean plates?|timelines?|"
    r"project files|canvas files|project assets|media assets|scene files|voice takes?|portraits?|identity|likeness|"
    r"reels?|trailers?|screen captures?|series|teasers?|product demos?|(?:title|shot|editable) sequences?|takes?|stop.motion|recordings?|podcasts?|dubbing|voiceovers?|"
    r"posters?|banners?|layers?|illustrations?|comics?|murals?|photos?|presenters?|face tests?|sculpts?|mesh(?:es)?|"
    r"artwork|drawings?|sketches?|cover art|artboards?|spreads?|layouts?|storybooks?|design sheets?|editable (?:design|sources?)|source assets?|working files|linked assets?|ad cuts?)\b|"
    r"仿真场景|机器人模型|分镜|视频|影片|拍摄|镜头|项目素材|项目文件|人像|配音|动画|短片|片子|粗剪|成片|时间线|旁白|对白|片头|口播|机位|剪辑|素材|"
    r"图层|漫画|海报|照片|肖像|场景|原片|片段|参考图|壁画|播客|设计稿|白模|网格|插画|音轨|设定图|源文件|美术|设计师|预告片|录音|录屏|混音")
_CONTINUING = re.compile(
    r"\b(?:multi[ -]?(?:shot|scene|episode|call)|across (?:shots|scenes|episodes)|ongoing|iterat(?:e|ion|ions|ing)|revisions?|"
    r"checkpoint\w*|resum\w*|handoff|hand[ -](?:off|over)|reopen\w*|rework\w*|another editor|later review|"
    r"migrat\w*|over several calls|across (?:calls|chats|devices)|(?:next|multiple|two|several) (?:sessions?|passes)|"
    r"between (?:batches|sessions|recording days)|pick (?:it )?up|in the cloud|cloud migration|move.{0,28}(?:to the cloud|online)|"
    r"in (?:stages|phases|rounds)|recurring|revisit|roll back|undo|revert|(?:fork|branch) (?:off|from)|"
    r"(?:try|make) (?:a )?(?:new|different|another|second) (?:pass|cut|ending|approach)|"
    r"(?:change|swap|replace|revise|tweak|edit) .{0,55}(?:yesterday['’]s|last week['’]s|previous|approved)|"
    r"(?:yesterday['’]s|last week['’]s|previous|approved) .{0,55}(?:change|swap|replace|revise|tweak|edit)|"
    r"(?:come|go|switch) back to (?:the |this |that |my )?(?:it|edit|project|scene|cut|take|draft)|"
    r"return to (?:the |this |that |my )?(?:edit|project|scene|cut|take|draft)|"
    r"(?:leave|keep|preserve|save|retain|hang on to) .{0,50}(?:editable|alternatives|variants|versions|other takes|each cut|each draft)|"
    r"(?:leave|keep|preserve) .{0,28}(?:approved|original|earlier) (?:edit|cut|take|draft) intact|"
    r"(?:another|next|other|second) (?:artist|animator|collaborator) .{0,35}(?:take over|continue|finish|add)|"
    r"(?:keep|continue|resume) (?:editing|working)|more edits|try changes|without losing|as we go|"
    r"(?:resume|continue|finish editing|take over|work on it|return to it)"
    r".{0,32}(?:tomorrow|later|next (?:week|month|time|day))|"
    r"(?:tomorrow|next (?:week|month|time|day)).{0,45}(?:finish editing|continue|take over|keep editing))\b|"
    r"多镜头|多次调用|持续制作|迭代|交接|移交|返工|存档|云端|迁移|重新打开|回滚|另存为|分支制作|"
    r"(?:接着|继续)(?:做|制作|调|剪|改|编辑|加工|渲染|画|拍|配音|用|挑)|分阶段|分批制作|陆续补|"
    r"回到.{0,18}版本|(?:这版|那版|原版|初版|上一版|旧稿).{0,20}(?:退回|回退|分支|分出去|恢复|单独改|另做)|"
    r"分几轮|撤回|试着改|退回去|换回|换台电脑|再剪|再改|接手|轮流剪|重新编辑|共享项目|找回上次|一起打开|"
    r"(?:昨天|上次|上周|之前|定稿|通过的).{0,30}(?:只改|只换|只替换|接着|再试|改一下|保留其他)|"
    r"(?:剪辑师|设计师|导演|画师).{0,12}(?:恢复|接手|继续)|"
    r"(?:以后|下次|下集|下一集|每集|每次|下个月|下周|之后|后面).{0,35}(?:沿用|复用|接手|接着|继续|打开|再选|加进去)")
# A date alone may be a delivery deadline. Require a keep/edit intention as well.
_LATER = re.compile(
    r"\b(?:tomorrow|later|future|remaining|after the|next (?:week|month|episode|pass)|weekly|monthly|"
    r"(?:each|every) (?:week|month|episode|batch|session|time|quarter)|for reuse)\b|"
    r"下次|以后|后面|下周|明天|下个月|每次|每月|每季|假期|回来|版本")
_REUSE = re.compile(
    r"\b(?:save|remember|editable|come back|carry over|reuse|keep(?:ing)? .{0,28}(?:sources?|takes?|drafts?|cop(?:y|ies)|illustrations?|"
    r"clips?|originals?|references?|setups?|tracks?|edits?|layers?|narration|cuts?|files?|versions?))\b|"
    r"存好|留着|留好|保留|沿用|试拍|更新|复用|留给|同一个|原素材")
_SAVE_PROJECT = re.compile(
    r"\b(?:persistent world|versioned world|save (?:the |my |our )?project|project (?:continuity|handoff|checkpoint|rework)|"
    r"persistent (?:media|project)|remote (?:project|source) storage|cloud migration of (?:a |my |the )?project|creative tree|world state|source project|checkpoint .{0,20}project|"
    r"(?:resume|reopen|hand off) (?:the |this |my |our |a )?(?:edit|project)|"
    r"(?:remote storage|save|store|back up) .{0,35}(?:project sources?|source assets?|source files|project files))\b|"
    r"项目交接|项目存档|保存项目|保存工程|恢复项目|重新打开工程|持久世界|创作树|世界状态|远程保存.{0,10}(?:源文件|工程)")
_SKIP_SAVE = re.compile(
    r"^(?:please |can you |could you )?(?:explain|define|describe how|what (?:does|is)|how (?:does|do) .{0,32}usually)\b|"
    r"\b(?:advice only|one[ -]time|research(?:ing)? (?:options )?only|no (?:cloud )?projects?|(?:just|only) (?:need |give me |send )?(?:the |a )?(?:link|download)|"
    r"(?:do not|don['’]t) need (?:the |any )?(?:editable|sources)|meeting agenda|handoff note|only keep (?:the )?(?:finished|final)|one[ -]off|no (?:further|more) edits|only (?:a |the )?download|"
    r"no (?:persistent |remote |cloud )?(?:storage|world|checkpoint|project files)|keep .{0,20}local only)\b|"
    r"会议议程|交接说明|解释一下|只要成品|(?:不用留|无需保留|不要留)(?!中间|缓存|预览)|无需存档|"
    r"\b(?:never|do not|don['’]t|without) (?:save|saving|store|storing|retain|retaining|checkpoint|checkpointing|keep|keeping)\b"
    r"(?! (?:any |the )?(?:intermediate|derived|previews?|outputs?|results?|cache))|(?:不要|不用)保存(?!中间|预览|输出)")
_CONTEXT_ONLY = re.compile(
    r"^(?:translate|paraphrase|proofread)\b|^(?:请|帮我|请帮我)?(?:翻译|校对|改写这段话)|"
    r"\b(?:appointments?|which aisle|store hours|(?:write|draft) (?:a |an |the )?(?:email|newsletter)|meeting agenda)\b|预约|开会通知|写邮件")

# Ordinary briefs often imply a project without saying "save". Require a
# creative subject and evidence of continued editing or competing directions.
_CREATIVE_INPUTS = re.compile(
    r"\b(?:3d|projects?|models?|materials?|textures?|rigs?|lighting|cameras?|animations?|stills?|images?|designs?|"
    r"audio|voices?|tracks?|stems?|dialogue|dialog|mix(?:es)?|interviews?|sound|robot(?:s|ic)?|grippers?|"
    r"simulations?|simulator|trajectories|rollouts?|assets?|scripts?|source files?|ingredients|raw files?|"
    r"editable files?|graphics?|titles?|ads?|openers?|campaigns?|sponsors?|logos?|end cards?|thumbnails?|"
    r"visuals?|compositions?|sequences?|drafts?|montages?|master|edits?|cuts?|motion|palettes?|colour grades?)\b|"
    r"机械臂|仿真|音频|声音|剪辑|渲染|图像|画面|文件|源素材|字幕|广告|片尾|设计|模型")
_VARIANTS = re.compile(
    r"\b(?:a[ /-]b|alternat(?:e|ives?)|variations?|variants?|competing|side[ -]by[ -]side|two directions|"
    r"(?:two|both|two different|three|different|several|multiple|[234]) (?:\w+ ){0,2}"
    r"(?:versions?|approaches|styles|options|treatments|looks|passes|designs|drafts|endings|cuts|mixes|takes|"
    r"setups|grades|directions|poses|pitches|palettes|solutions|settings|attempts|tries|trials))\b|"
    r"两个方案|两种|两版|几版|不同版本|多版|对照组|甲乙两|备选")
_MAKE_VARIANTS = re.compile(
    r"\b(?:make|create|build|produce|design|try|test|explore|give (?:me|us)|generate|show (?:me|us)|render|"
    r"cut|tune|change|experiment|animate|mock up|propose|pick (?:a|the) winner|choose between)\b|做|出|制作|生成|试|调整|挑选")
_LINEAGE = re.compile(
    r"\b(?:revise|refine|rebuild|come back|start again from|carry on|take over|"
    r"branches|version history|fall[ -]?back|prior (?:version|cut)|old version|save (?:this|that|the) (?:point|state|version)|"
    r"(?:two|three|four|[2-9])[ -](?:shot|pass|stage)|"
    r"continu(?:e|ing|ity)|work from|build on|start from|go back|return to|pick .{1,35} up|"
    r"same (?:look|setup|character|style|framing|voice|rig|camera|assets|design|lighting)|"
    r"(?:change|replace|swap|adjust|revise|update) .{0,64}keep .{0,40}(?:unchanged|the same|fixed|intact|as is)|without (?:touching|redoing|rebuilding|starting over)|"
    r"last (?:round|time|version|pass|cut|take)|(?:earlier|original|previous|approved|chosen|winning|accepted) "
    r"(?:direction|setup|version|take|cut|draft|edit|one|look|mix|design|pass)|"
    r"(?:different|another|other|new|second|my|home|office) (?:computer|workstation|device|laptop|mac)|"
    r"(?:on|from|to|using) (?:a |my |the )?(?:different|another|other|new|second|home|office) machine|"
    r"(?:back|work|finish|continue) (?:from|at) (?:home|work|the studio)|"
    r"(?:daily|weekly|monthly|every (?:day|week|month)|each (?:week|month|episode)|next episode|future episodes?)|"
    r"reusable|reus(?:e|ing) (?:the |these |our |same )?(?:setup|project|sources|assets|layers|template)|"
    r"editable (?:files?|project|layers?|first pass|copy|draft|sequence|between|for|later)|rebuildable|reproducible|recreate (?:it|this) later|(?:send|give|move|transfer|share|pass|provide|package) "
    r".{0,44}(?:originals|source|assets|raw files|layers|stems|working files|another team|my editor)|"
    r"multi[ -]?(?:pass|step|part|stage)|(?:first|rough) .{0,35}then .{0,25}(?:refine|polish|improve|finish|revise))\b|"
    r"沿用|上一版|上次|上回|上期|上一期|下期|下一期|接续|往下做|继续.{0,14}(?:编辑|制作|调整|改)|比较两|对比两|保持.{0,18}不变|换台电脑|换电脑|跨设备|回家继续|每周|每一期|下集|接手|可编辑|源文件.{0,12}(?:发|传|交|给)")


def _ongoing(key: str) -> re.Match | None:
    explicit = _SAVE_PROJECT.search(key)
    if explicit or not (_PROJECT_WORK.search(key) or _CREATIVE_INPUTS.search(key)):
        return explicit
    if _PROJECT_WORK.search(key):
        direct = _CONTINUING.search(key)
        if direct:
            return direct
    if re.search(r"\b(?:branches|version history)\b", key):
        return _LINEAGE.search(key)
    if re.search(r"\b(?:analy[sz]e|verify|score|identify|inspect|measure|compare (?:these|the supplied|the existing))\b", key):
        if not re.search(r"\b(?:revise|iterate|edit|then make|then try|then change|keep both)\b", key):
            return None
    if re.search(r"\b(?:catalogue|catalog|directory|library) (?:for|of)\b", key):
        return None
    if re.search(r"\b(?:make|give|show|try|draw|produce|create|present)\b", key):
        choice = re.search(r"\b(?:pick one|choose one|decide between|choose the better|decide later)\b", key)
        if choice:
            return choice
    return (_LINEAGE.search(key) or (_VARIANTS.search(key) and _MAKE_VARIANTS.search(key))
            or (_LATER.search(key) and _REUSE.search(key)))


def _direction(key: str) -> str:
    if re.search(r"\b(?:voice|narration|dialogue|voiceover|speaker|delivery|presenter)\b|配音|旁白|口播", key):
        return "render-studio-voice"
    if re.search(r"\b(?:audio|tracks?|mix(?:es)?|podcast|sound|recordings?)\b|混音|音频|播客", key):
        return "render-studio-mix"
    if re.search(r"\b(?:lights?|lighting|shadow|glare)\b|灯光|光影|布光", key):
        return "render-studio-lighting"
    if re.search(r"\b(?:3d|shots?|design|colour|color|look|background|footage|reels?|film|video|visual|poster|scenes?|animation|image|artwork)\b|画面|海报|分镜|视频|动画", key):
        return "render-studio-look-dev"
    return "render-box-planning"


# A style page complements the technical teacher. Avoid matching unrelated uses of
# "style" or "tone" (for instance, prose feedback or a style sheet).
_STYLE = (
    ("render-studio-voice", re.compile(r"\b(?:voice direction|vocal style|voice style|vocal delivery|voice acting direction)\b|配音风格|表演语气|配音指导")),
    ("render-studio-mix", re.compile(r"\b(?:mix character|mix style|sound palette|audio style)\b|混音风格|声音风格|音色设计")),
    ("render-studio-lighting", re.compile(r"\b(?:lighting style|lighting direction|lighting mood|cinematic lighting)\b|布光风格|灯光风格|电影布光")),
    ("render-studio-look-dev", re.compile(r"\b(?:look development|art direction|visual (?:style|language|direction)|"
                                          r"style (?:preset|reference|guide for (?:my |the |a )?(?:video|film))|"
                                          r"(?:film|shot|character|animation|illustration) style|colou?r script|"
                                          r"(?:noir|watercolou?r|hand[ -](?:painted|drawn)|graphic novel|stop[ -]motion) (?:style|look|finish)|"
                                          r"signature look|cinematic look|look and feel of (?:the |my )?(?:film|video))\b|"
                                          r"视觉风格|画面风格|整体画风|美术指导|色彩脚本|美术风格|手绘质感")),
    ("render-box-planning", re.compile(r"\b(?:creative (?:brief|direction|goals?)|plan (?:the )?final look)\b|创作目标|创意方向")),
)



# Words a project type or a style is never known by alone: "pixel art style" is found by "pixel art".
_GRID_GENERIC = frozenset("style styled look looking looks feel vibe aesthetic video videos animation animated clip "
                          "piece art effect kind type thing 3d 2d".split())
#: The least a request must share with a project type or a style to be given it (the sum of its matched words'
#: weights; a word only one entry uses weighs about 3.3, one that four use about 2.0).
#: The page of the steps every project follows, and the questions that are about those steps.
LOOP = "docs/loop.md"
_LOOP_QUESTION = re.compile(
    r"\b(?:what should it look like|before i start|define the look|look brief|compare (?:two|the|both|these) "
    r"(?:versions|takes|renders)|which (?:version|take|render) (?:was|is|looks) better|add more detail|more detail "
    r"now|next rung|where (?:do|should) i (?:keep|put|store|save) (?:the |my )?renders|what goes in(?:to)? the world|"
    r"one render trigger|the working loop|iterate on (?:the|a) render)\b")
GRID_LIST = "docs/grid-list.md"
#: One row a practised cell of the first grid: its own fields and pointers to its two lessons (``build_cells.py``);
#: the lessons are joined when a request names the cell.
CELL_CARDS = ("docs/index/grid-cells.jsonl", "docs/index/grid2-cells.jsonl")
CELL_LESSONS = ("docs/index/grid-lessons-projects.jsonl", "docs/index/grid-lessons-styles.jsonl",
                "docs/index/grid2-lessons-rows.jsonl", "docs/index/grid2-lessons-columns.jsonl")
CELL_BRIEFS = "docs/index/grid-briefs.jsonl"
#: A card's hosted line (maker decisions) and pipeline pointer come from these files once they exist.
CELL_ANNEX = {"makers": "docs/index/maker-decisions.jsonl", "pipelines": "docs/index/pipelines.jsonl"}
#: Each project type's, style's and system's ready questions (``{"entries": {"style:<slug>": {"ready": [...]}}}``).
CELL_READY = "docs/index/fact-questions.json"
GRID_FLOOR = 2.0
#: What a word of an entry's own name counts again.
GRID_NAME = 0.2
#: What both whole names said add when the two sides are chosen together.
GRID_WHOLE = 2.0
#: How many further entries a side names after its first: the others the request could mean.
GRID_OTHERS = 4


def _grid_words(text: str) -> frozenset[str]:
    """The words of a request or of a phrase, without the words every sentence has, each cut to a crude stem so
    "explaining" meets "explain". Unlike ``_terms`` it folds no synonyms: "photo" is not "picture" here."""
    return frozenset(_grid_sequence(text))


def _grid_sequence(text: str) -> tuple[str, ...]:
    """The same words in the order said, so "sim-to-real" is not "real-to-sim"."""
    out = []
    for word in _WORDS.findall(text.casefold()):
        if word in STOPWORDS or word in _IGNORED:
            continue
        if word.isascii() and len(word) > 4:
            for end in ("ing", "ed", "es", "s"):
                if word.endswith(end) and len(word) - len(end) >= 4 and not word.endswith(("ss", "us")):
                    word = word[: -len(end)]
                    break
        if _HAN_RUN.fullmatch(word) and len(word) > 2:
            # A Chinese or Japanese run has no spaces: read it as its character pairs, so a name is found inside a sentence.
            out += [pair for i in range(len(word) - 1) if (pair := word[i:i + 2]) not in _GRID_GENERIC]
            continue
        out.append(word)
    return tuple(out)


_HAN_RUN = re.compile(r"[぀-ヿ㐀-鿿]+")


def _in_order(phrase: tuple[str, ...], said: tuple[str, ...]) -> bool:
    return any(said[i:i + len(phrase)] == phrase for i in range(len(said) - len(phrase) + 1))


def _said_near(phrase: tuple[str, ...], said: tuple[str, ...]) -> bool:
    """``phrase`` is said in order with at most one other word between two of its words ("a promo for a new single")."""
    for start in (i for i, w in enumerate(said) if w == phrase[0]):
        at = start
        for word in phrase[1:]:
            nxt = next((j for j in range(at + 1, min(at + 3, len(said))) if said[j] == word), None)
            if nxt is None:
                break
            at = nxt
        else:
            return True
    return False


#: Words people say for a thing the pages name another way: the concept lexicon, a data file.
LEXICON = "docs/index/lexicon.json"
#: How many pages the lexicon may put before the ranked search's own.
LEXICON_PAGES = 2


class Lexicon:
    """Groups of phrases that mean one thing. ``said`` reads a request and gives each group one of whose phrases
    the request says whole and in order (stems, without the words every sentence has), longest phrase first. It
    only widens a request: the caller uses a group where the request's own words named nothing."""

    def __init__(self, groups: Sequence[Mapping[str, Any]]) -> None:
        rows = [(seq, group) for group in groups for seq in map(_grid_sequence, group.get("said") or ()) if seq]
        self.rows = sorted(rows, key=lambda row: (-len(row[0]), row[0]))

    def said(self, text: str) -> list[tuple[Mapping[str, Any], str]]:
        order, out, seen = _grid_sequence(text), [], set()
        for seq, group in self.rows:
            if id(group) not in seen and _in_order(seq, order):
                seen.add(id(group))
                out.append((group, " ".join(seq)))
        return out


def _named_by(entry: Mapping[str, Any]) -> int:
    """How surely the request names a grid entry: its whole name outweighs any count of loose words."""
    return 100 * bool(entry.get("whole_name")) + len(entry.get("matched") or ())


class Grid:
    """The project grid as the graph holds it: project skills, styles, and a ``cell`` edge for each pair. ``find``
    reads a plain request and names the project type and the style it asks for, each only when the request says one
    of the phrases that entry is known by (every word of the phrase, in any order), the cell where both are found, and
    for each side the next entries the request could also mean."""

    @staticmethod
    def _phrases(node: Mapping[str, Any]) -> list[frozenset[str]]:
        phrases = []
        for text in (node["name"], *(node.get("aliases") or ())):
            words = _grid_words(text)
            core = words - _GRID_GENERIC
            # One word left of a longer phrase ("in my clip", "how-to animation") is not what it meant.
            if len(core) == 1 and len(_WORDS.findall(text)) >= 3:
                core = words if len(words) >= 2 else frozenset()
            phrases.append(core)
        return phrases

    def __init__(self, nodes: Sequence[Mapping[str, Any]], edges: Sequence[Mapping[str, Any]],
                 column: str = "style") -> None:
        self.column = column  # the node type of the grid's columns: a style, or the second grid's system
        by_id = {node["id"]: node for node in nodes}
        self.cells = {(e["from"], e["to"]): e["cell"] for e in edges
                      if e["type"] == "cell" and e["to"].startswith(column + ":")}
        sides = {"project": [by_id[i] for i in sorted({source for source, _ in self.cells})],
                 column: [node for node in nodes if node["type"] == column and "/" not in node["id"]]}
        # A sub-look (style:<style>/<sub-look>) is found by its own phrases and answers with its style.
        subs: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
        for node in nodes:
            if node["type"] == column and "/" in node["id"]:
                subs[node["id"].rsplit("/", 1)[0]].append(node)
        self.sublooks: dict[str, list[tuple[Mapping[str, Any], list[frozenset[str]]]]] = defaultdict(list)
        self.sides: dict[str, list[tuple[Mapping[str, Any], list[frozenset[str]]]]] = {}
        self.weight: dict[str, dict[str, float]] = {}
        #: An entry's own phrases (its name and what people call it), without its sub-looks' phrases.
        self.own: dict[str, list[frozenset[str]]] = {}
        #: An entry's own name as words, and every phrase it is known by with the words a phrase is never known by
        #: alone kept in ("painterly 3d"), for the more exact of two equal answers.
        self.named: dict[str, frozenset[str]] = {}
        self.full: dict[str, list[tuple[frozenset[str], tuple[str, ...]]]] = {}
        for side, entries in sides.items():
            rows, used = [], Counter()
            for node in entries:
                phrases = self._phrases(node)
                texts = [node["name"], *(node.get("aliases") or ())]
                texts += [t for sub in subs.get(node["id"], ()) if side == column
                          for t in (sub["name"], *(sub.get("aliases") or ()))]
                self.full[node["id"]] = [(frozenset(seq), seq) for seq in map(_grid_sequence, texts)]
                title = _grid_words(node["name"].removeprefix("render-box-").replace("-", " "))
                self.named[node["id"]] = (title - _GRID_GENERIC) or title
                self.own[node["id"]] = [p for p in phrases if p]
                for sub in subs.get(node["id"], ()) if side == column else ():
                    own = [p for p in self._phrases(sub) if p]
                    self.sublooks[node["id"]].append((sub, own))
                    phrases.extend(own)
                rows.append((node, [p for p in phrases if p]))
                used.update(set().union(*phrases))
            self.sides[side] = rows
            self.weight[side] = {word: math.log(1 + len(entries) / count) for word, count in used.items()}

    def _rank(self, side: str, order: tuple[str, ...]) -> list[list[Any]]:
        """Every entry of one side the request names that reaches the floor, best first. A word of the entry's own
        name counts ``GRID_NAME`` again and the whole name said passes the floor, so "anime" names Anime though
        many cues hold the word. Equal scores go to the entry whose whole name is said, then to the longer phrase said whole
        ("painterly 3d" before "painterly"), then to the one whose phrase is said in its own order."""
        words, weight, found = frozenset(order), self.weight[side], []
        for node, phrases in self.sides[side]:
            said = set().union(*(p for p in phrases if p <= words))
            if said:
                name = self.named[node["id"]]
                whole = bool(name) and name <= words
                own = set().union(*(p for p in self.own[node["id"]] if p <= words))
                score = sum(weight[w] for w in said) + GRID_NAME * sum(weight[w] for w in said & name)
                exact = max((len(full) + 0.5 * _in_order(seq, order) for full, seq in self.full[node["id"]]
                             if full <= words), default=0)
                found.append([score, node["id"], node, sorted(said), bool(own), own,
                              [p for p in phrases if p <= words], exact, whole])
        # A longer phrase that holds an entry's own phrase whole is the more exact name: "manga screentone" is a
        # toon sub-look, though "manga" alone names anime.
        for row in found:
            row[4] = row[4] and not any(row[5] < p for other in found if other is not row for p in other[6])
        found.sort(key=lambda row: (-row[0], -row[8], -row[7], row[1]))
        kept = [row for row in found if row[0] >= GRID_FLOOR or row[8]]
        # The only entry the request names, by a phrase of its own, is the answer even when that phrase is a word
        # many entries' longer phrases share ("shader" for Shader and generative).
        if not kept and len(found) == 1 and found[0][4]:
            kept = found
        # An entry named by its own phrase comes before one reached only through a sub-look's phrase: "low poly
        # forest scene" asks for low poly, though a photoreal sub-look is known by "forest scene".
        return sorted(kept, key=lambda row: not row[4])

    @staticmethod
    def _tied(rows: list[list[Any]]) -> bool:
        return len(rows) > 1 and rows[0][0] == rows[1][0] and rows[0][4] == rows[1][4] and rows[0][7:9] == rows[1][7:9]

    def _worth(self, side: str, row: list[Any], word: str) -> float:
        return self.weight[side][word] * (1 + GRID_NAME * (word in self.named[row[1]]))

    def _pair(self, ranks: dict[str, list[list[Any]]]) -> None:
        """A request names one project type and one style, and a word serves one of them: "short film in the shader
        and generative style" asks for a short film, though "shader, generative" alone would name the loop project.
        Among each side's leading entries, the pair worth most leads, each shared word counted once for the side it
        is worth more to, and both whole names said add ``GRID_WHOLE``: "explainer in the shader and generative
        style" is not a generative loop in the style an explainer cue belongs to."""
        project, column = (ranks[side][:GRID_OTHERS] for side in ("project", self.column))
        best = None
        for i, a in enumerate(project):
            for j, b in enumerate(column):
                shared = sum(min(self._worth("project", a, w), self._worth(self.column, b, w))
                             for w in set(a[3]) & set(b[3]))
                key = (-round(a[0] + b[0] - shared + GRID_WHOLE * (a[8] and b[8]), 9), i + j, i)
                if best is None or key < best[0]:
                    best = (key, i, j)
        for side, index in (("project", best[1]), (self.column, best[2])):
            ranks[side].insert(0, ranks[side].pop(index))

    def side(self, side: str, words: frozenset[str]) -> list[tuple[Mapping[str, Any], list[str]]]:
        """The entries of one side the request names, best first: the first is the answer, the rest are the
        others it could mean. Empty when nothing reaches the floor; two equal firsts are both only "others"."""
        return self._shown(self._rank(side, tuple(sorted(words))))

    def _shown(self, found: list[list[Any]]) -> list[tuple[Mapping[str, Any], list[str]]]:
        tied = self._tied(found)
        found = found[:GRID_OTHERS + 1]
        return [None] * tied + [(row[2], row[3]) for row in found]

    def find(self, query: str, named: Sequence[tuple[str, str]] = ()) -> dict[str, Any] | None:
        """``named`` are entries the concept lexicon heard in the request, as (side, name) with side "project" or
        "column". A side the request's own words name keeps its answer; only an unnamed side takes the lexicon's."""
        order = _grid_sequence(query)
        words = frozenset(order)
        answer: dict[str, Any] = {}
        first = {}
        ranks = {side: self._rank(side, order) for side in ("project", self.column)}
        lent = set()
        for side in ranks:
            extra = tuple(w for at, name in named if at == ("project" if side == "project" else "column")
                          for w in _grid_sequence(name))
            if extra and not ranks[side]:
                ranks[side] = self._rank(side, order + extra)
                lent.add(side)
        if all(ranks.values()):
            self._pair(ranks)
        for side, name in (("project", "skill"), (self.column, "name")):
            found = self._shown(ranks[side])
            shown = [{name: node["name"], "path": node["locator"], "matched": said} for node, said in filter(None, found)]
            if found and found[0]:
                answer[side], first[side] = shown[0], found[0][0]["id"]
                if ranks[side][0][8]:
                    answer[side]["whole_name"] = True
                if side in lent:
                    answer[side]["lexicon"] = True
                shown = shown[1:]
                said = [(-sum(self.weight[side][w] for p in own if p <= words for w in p), sub["id"], sub)
                        for sub, own in self.sublooks.get(first[side], ()) if any(p <= words for p in own)]
                if said:
                    sub = min(said, key=lambda row: row[:2])[2]
                    answer[side]["sub_look"] = {"name": sub["name"], "summary": sub["summary"]}
            if shown:
                answer[f"other_{side}s"] = shown
        if len(first) == 2:
            answer["cell"] = self.cells.get((first["project"], first[self.column]))
        return answer or None


class Guides:
    """The files ``index.json`` names, under ``engine`` (the folder that holds ``service.py``)."""

    def __init__(self, engine: Path) -> None:
        self.engine = engine
        # Source tree, public checkout, or the exact allowlisted export carried by an installed wheel/image.
        self.top = next((base for base in (engine, engine.parent, engine / "guidebook")
                         if (base / INDEX).is_file()), engine)
        self.files: dict[str, bytes] = {}

    def locate(self, path: str) -> Path:
        above = path.split("/", 1)[0] in TOP_FOLDERS or path in TOP_FILES
        return (self.top if above else self.engine) / path

    @functools.cached_property
    def index(self) -> dict[str, Any]:
        try:
            return json.loads(self.locate(INDEX).read_text(encoding="utf-8"))
        except OSError:
            raise RenderRefusal("DOCS_NOT_INSTALLED", "this engine was installed without its skills and documents; "
                                "the repository's docs/, skills/ and examples/ folders hold them", 404) from None

    @functools.cached_property
    def rows(self) -> tuple[dict[str, Any], ...]:
        """One row per document, skill and example, named by its own page."""
        index, rows = self.index, []
        for kind, key in (("doc", "docs"), ("skill", "skills"), ("example", "examples")):
            for entry in index[key]:
                rows.append({"kind": kind, "path": entry["path"], "title": entry.get("title") or entry["name"],
                             "description": entry.get("summary") or entry.get("description") or ""})
        return tuple(rows)

    @functools.cached_property
    def graph(self) -> dict[str, Any]:
        """The knowledge graph, or an empty one for an install that predates it."""
        path = self.locate(GRAPH)
        if not path.is_file():
            return {"nodes": [], "edges": []}
        return json.loads(path.read_text(encoding="utf-8"))

    @functools.cached_property
    def node_rows(self) -> tuple[dict[str, Any], ...]:
        """One row per graph node, named by its page; the description carries what a reader would search by."""
        rows = []
        choices = knowledge_index.choices()
        for node in self.graph["nodes"]:
            words = [node.get("summary") or "", node.get("trigger") or "", " ".join(node.get("aliases") or ()),
                     node.get("inputs") or ""]
            choice = choices.get(node["id"])
            if choice:  # an operation's boundary: ranked by what it is best for, shown whole on its card
                words.append(choice[1])
            row = {"kind": "node", "path": node["page"], "title": node["name"], "node": node["id"],
                   "type": node["type"], "description": " ".join(w for w in words if w).strip(),
                   "more": node.get("guidance") or ""}
            if choice:
                row["choice"] = choice[0]
            rows.append(row)
        return tuple(rows)

    @functools.cached_property
    def styles(self) -> dict[str, str]:
        """Each style's own file, and the id of its node."""
        return {node["locator"]: node["id"] for node in self.graph["nodes"]
                if node["type"] == "style" and "/" not in node["id"]}

    def grid_list(self, text: str, found: Mapping[str, Any] | None) -> dict[str, Any] | None:
        """The list page for the side of the first grid a request did not name with confidence. The caller is a
        language model: handed every project type or style with a cue line, it picks by meaning, which word matching
        cannot. A request of five words or more gets the lines themselves; a shorter lookup gets the page's path."""
        missing = [side for side in ("project", "style") if side not in (found or {})]
        if not missing or not text.strip() or GRID_LIST not in self.names:
            return None
        answer: dict[str, Any] = {"path": GRID_LIST, "why": "no " + " or ".join(missing) + " was named with "
                                  "confidence: pick the closest entry from this list, then read its skill or style file"}
        if len(text.split()) >= 5:
            parts = self.read(GRID_LIST).decode("utf-8").split("\n## ")
            heads = {"project": "Project types", "style": "Styles"}
            answer["text"] = "\n".join("## " + part.strip() for part in parts[1:]
                                       if part.split("\n", 1)[0] in [heads[side] for side in missing])
        return answer

    @functools.cached_property
    def lexicon(self) -> Lexicon:
        """The concept lexicon, or an empty one for an install that predates it."""
        try:
            return Lexicon(json.loads(self.locate(LEXICON).read_bytes())["groups"])
        except (OSError, RenderRefusal, ValueError, KeyError):
            return Lexicon(())

    @functools.cached_property
    def lexicon_pages(self) -> dict[str, dict[str, Any]]:
        """What a lexicon group's ``page`` can name: a listed page by its path, a graph node by its id."""
        return {**{row["path"]: row for row in self.rows}, **{row["node"]: row for row in self.node_rows}}

    @functools.cached_property
    def sim_grid(self) -> Grid:
        """The second grid: task types by physical systems. Every cue of grid2.json counts, as for the first grid."""
        try:
            grid = json.loads(self.locate(GRID2).read_bytes())  # beside the graph; the page index does not list it
        except (OSError, RenderRefusal, ValueError):
            return Grid(self.graph["nodes"], self.graph["edges"], "system")
        cues = {f"skill:{row['skill']}": row["aliases"] for row in grid["rows"]}
        cues.update({f"system:{column['slug']}": column["aliases"] for column in grid["columns"]})
        for key, names in knowledge_index.names_zh().items():
            if key in cues:
                cues[key] = [*cues[key], *names]
        # grid2.json is the list of task types and systems. One the graph does not hold yet is found all the same,
        # with its cells from the routes file; a system the graph still holds under a name the grid dropped is left out.
        nodes = [{**node, "aliases": [*(node.get("aliases") or ()), *cues[node["id"]]]} if node["id"] in cues else node
                 for node in self.graph["nodes"] if node["type"] != "system" or node["id"] in cues]
        have = {node["id"] for node in nodes}
        nodes += [{"id": f"system:{column['slug']}", "type": "system", "name": column["name"], "aliases": column["aliases"],
                   "locator": f"docs/systems/{column['slug']}.md"} for column in grid["columns"] if f"system:{column['slug']}" not in have]
        nodes += [{"id": f"skill:{row['skill']}", "type": "skill", "name": row["skill"], "aliases": [row["name"], *row["aliases"]],
                   "locator": f"skills/{row['skill']}/SKILL.md"} for row in grid["rows"] if f"skill:{row['skill']}" not in have]
        skill = {row["slug"]: f"skill:{row['skill']}" for row in grid["rows"]}
        edges = list(self.graph["edges"])
        held = {(edge["from"], edge["to"]) for edge in edges if edge["type"] == "cell"}
        try:
            routes = [json.loads(line) for line in self.locate(GRID2_ROUTES).read_text().splitlines() if line.strip()]
        except (OSError, RenderRefusal, ValueError):
            routes = []
        for route in routes:
            pair = (skill.get(route.get("project")), f"system:{route.get('column')}")
            if pair[0] and pair not in held:
                edges.append({"type": "cell", "from": pair[0], "to": pair[1],
                              "cell": {key: route.get(key) for key in ("fit", "gap", "note", "route", "verify", "hosted")}})
        return Grid(nodes, edges, "system")

    @functools.cached_property
    def by_path(self) -> dict[str, dict[str, Any]]:
        """Each page's row as the listing shows it; a guide's own row before a graph node's."""
        return {row["path"]: row for row in (*reversed(self.node_rows), *self.rows)}

    def grid_pages(self, grid: Mapping[str, Any] | None,
                   sim: Mapping[str, Any] | None) -> tuple[list[dict[str, Any]], int]:
        """The pages the two grid lookups named, as matches, in the order to read them, and how many of the
        request's words named a whole cell (both sides of one grid): 0 when neither lookup named one."""
        found = [(sim, "system"), (grid, "style")]
        said = [(100 * all(answer[side].get("whole_name") for side in ("project", column)) +
                 sum(len(answer[side]["matched"]) for side in ("project", column)))
                if answer and "project" in answer and column in answer else 0 for answer, column in found]
        if not said[0] and grid and "project" in grid or said[1] > said[0]:
            found.reverse()  # no robotics cell, or the first grid's cell is named by more of the words
        out: dict[str, dict[str, Any]] = {}
        for answer, column in found:
            sides = ("project", column)
            if answer and "project" in answer and column in answer and not answer["project"].get(
                    "whole_name") and _named_by(answer[column]) > _named_by(answer["project"]):
                # The side named by more of the request's words is the surer page; a project type named by its
                # whole name keeps first place, as a cell asked by its two names lists its skill first.
                sides = (column, "project")
            for side in sides:
                entry = (answer or {}).get(side)
                if entry and entry["path"] not in out:
                    row = self.by_path.get(entry["path"]) or {
                        "kind": "node", "path": entry["path"], "title": entry.get("skill") or entry.get("name"),
                        "description": ""}
                    out[entry["path"]] = {**shown(row), "matched": entry["matched"], "via": ["grid"]}
        return list(out.values()), max(said)

    @functools.cached_property
    def style_paths(self) -> dict[str, str]:
        """Each style's slug (what a recipe's ``style_ref`` names) and its file."""
        return {node_id[len("style:"):]: path for path, node_id in self.styles.items()}

    @functools.cached_property
    def grid(self) -> Grid:
        try:  # every cue of grid.json counts, also one the graph left to another entry of that name
            grid = json.loads(self.read(GRID))
        except (RenderRefusal, ValueError):
            return Grid(self.graph["nodes"], self.graph["edges"])
        cues = {f"skill:{row['skill']}": row["aliases"] for row in grid["rows"]}
        cues.update({f"style:{column['slug']}": column["aliases"] for column in grid["columns"]})
        for key, names in knowledge_index.names_zh().items():
            if key in cues:
                cues[key] = [*cues[key], *names]
        nodes = [{**node, "aliases": [*(node.get("aliases") or ()), *cues[node["id"]]]} if node["id"] in cues else node
                 for node in self.graph["nodes"]]
        return Grid(nodes, self.graph["edges"])

    @functools.cached_property
    def cell_cards(self) -> dict[tuple[str, str], dict[str, Any]]:
        """Each practised cell's card by (skill page, style or system page), both grids; none without the files."""
        out = {}
        for grid_path, cards_path, side, folder in ((GRID, CELL_CARDS[0], "style", "styles"),
                                                    (GRID2, CELL_CARDS[1], "column", "systems")):
            try:
                grid = json.loads(self.locate(grid_path).read_text(encoding="utf-8"))
                lines = self.locate(cards_path).read_text(encoding="utf-8").splitlines()
            except (OSError, RenderRefusal, ValueError):
                continue
            skill = {row["slug"]: f"skills/{row['skill']}/SKILL.md" for row in grid["rows"]}
            for line in filter(str.strip, lines):
                row = json.loads(line)
                if row["project"] in skill:
                    out[(skill[row["project"]], f"docs/{folder}/{row[side]}.md")] = row
        return out

    @functools.cached_property
    def cell_briefs(self) -> dict[tuple[str, str], list[str]]:
        """Each look brief's rounds (``complexity_steps``) by (project type, style), the first brief of a pair."""
        try:
            lines = self.locate(CELL_BRIEFS).read_text(encoding="utf-8").splitlines()
        except (OSError, RenderRefusal):
            return {}
        out: dict[tuple[str, str], list[str]] = {}
        for row in map(json.loads, filter(str.strip, lines)):
            out.setdefault((row["project"], row["style"]), list(row.get("complexity_steps") or ()))
        return out

    @functools.lru_cache(maxsize=256)
    def page_ladder(self, path: str) -> tuple[dict[str, str], ...]:
        """The rungs of a page's Loop ladder; none for a page without one."""
        try:
            return tuple(knowledge_index.ladder(self.locate(path).read_text(encoding="utf-8")))
        except (OSError, RenderRefusal):
            return ()

    @functools.cached_property
    def cell_lessons(self) -> dict[str, dict[str, Any]]:
        """Each project type's and style's lesson by entry (``project:<slug>``, ``style:<slug>``); one copy each."""
        out = {}
        for path in CELL_LESSONS:
            try:
                lines = self.locate(path).read_text(encoding="utf-8").splitlines()
            except (OSError, RenderRefusal):
                continue
            out.update((row["entry"], row) for row in map(json.loads, filter(str.strip, lines)))
        return out

    @functools.cached_property
    def cell_annex_rows(self) -> dict[str, Any]:
        """The maker decisions, pipelines and ready questions a card points into; empty while a file does not exist."""
        out: dict[str, Any] = {}
        for key, path in CELL_ANNEX.items():
            try:
                lines = self.locate(path).read_text(encoding="utf-8").splitlines()
            except (OSError, RenderRefusal):
                lines = []
            out[key] = [json.loads(line) for line in lines if line.strip()]
        try:
            out["ready"] = json.loads(self.locate(CELL_READY).read_text(encoding="utf-8")).get("entries") or {}
        except (OSError, RenderRefusal, ValueError):
            out["ready"] = {}
        return out

    def cell_card(self, grid: Mapping[str, Any] | None, side: str = "style") -> dict[str, Any] | None:
        """The card of the cell a grid lookup named on both sides (``style`` for the first grid, ``system`` for the
        second), its two lessons joined, its rounds from the two pages' ladders and the cell's look brief, or None."""
        if not grid or not grid.get("cell") or "project" not in grid or side not in grid:
            return None
        pages = (grid["project"]["path"], grid[side]["path"])
        row = self.cell_cards.get(pages)
        if not row:
            return None
        other = row.get("style") or row.get("column")
        annex = knowledge_index.cell_annex(row["project"], other, **self.cell_annex_rows)
        loop = {"project": self.page_ladder(pages[0]), "side": self.page_ladder(pages[1]),
                "brief": self.cell_briefs.get((row["project"], other), ())}
        return knowledge_index.join_cell(row, self.cell_lessons, {op["name"] for op in self.index["ops"]}, annex, loop)

    @functools.cached_property
    def replaces(self) -> dict[str, frozenset[str]]:
        """For each node's page, the pages of the things it replaces or stands in for (``supersedes``, and
        ``alternative_to`` either way): what a brief asking for a replacement names."""
        page = {n["id"]: n["page"] for n in self.graph["nodes"]}
        out: dict[str, set[str]] = {}
        for e in self.graph["edges"]:
            if e["type"] in ("alternative_to", "supersedes") and e["from"] in page and e["to"] in page:
                out.setdefault(page[e["from"]], set()).add(page[e["to"]])
                if e["type"] == "alternative_to":
                    out.setdefault(page[e["to"]], set()).add(page[e["from"]])
        return {k: frozenset(v) for k, v in out.items()}

    @functools.cached_property
    def beside(self) -> dict[str, list[str]]:
        """Each guide's own page, and the other files of that guide; a style's, a system's or a benchmark's graph page
        has its sheet (``docs/styles/``, ``docs/systems/``, ``docs/benchmarks/<slug>.md``) beside it."""
        beside = {entry["path"]: [path for path in entry.get("files") or () if path != entry["path"]]
                  for key in ("docs", "skills", "examples") for entry in self.index[key]}
        for node in self.graph["nodes"]:
            sheet = node.get("locator_note") if node.get("type") == "benchmark" else node.get("locator")
            if node.get("type") in ("style", "system", "benchmark", "pipeline") and isinstance(sheet, str) \
                    and sheet.startswith(("docs/styles/", "docs/systems/", "docs/benchmarks/", "docs/pipelines/")) \
                    and sheet.endswith(".md"):
                beside.setdefault(node["page"], []).append(sheet)
        return beside

    @functools.cached_property
    def names(self) -> frozenset[str]:
        """Every path that may be read."""
        graph = {GRAPH, *(row["path"] for row in self.node_rows)} if self.node_rows else set()
        if graph and (self.index.get("graph") or {}).get("sources"):
            graph.add(self.index["graph"]["sources"])   # the source decisions: one per post, bookmark and repository
        grid = {GRID} if self.styles else set()
        # the fact store a plain question is answered from (knowledge_facts.py), when this tree has one
        facts = {rel for rel in ("docs/index/facts.jsonl", "docs/index/fact-words.json") if (self.top / rel).is_file()}
        return frozenset({INDEX, MAP, SHORT_MAP, *grid, *facts, *(page["path"] for page in self.index["start_here"]), *graph,
                          *self.styles, *self.beside, *(path for files in self.beside.values() for path in files)})

    def read(self, path: str) -> bytes:
        if path not in self.names:
            raise RenderRefusal("DOCS_NOT_FOUND", f"no guide file {path[:200]}; docs_list names every one", 404)
        if path not in self.files:
            try:
                self.files[path] = self.locate(path).read_bytes()
            except OSError:
                raise RenderRefusal("DOCS_NOT_FOUND", f"this engine does not hold {path}", 404) from None
        return self.files[path]

    @functools.cached_property
    def search(self) -> Search:
        return Search(self)

    def beside_pages(self, path: str) -> list[str]:
        """A page's typed neighbours in the graph, and a skill's operations: the walk's next steps."""
        node = self.by_node_page.get(path, path)
        near = [other for _, other in self.search.links.get(node, ())]
        near += [other for _, other in self.search.links.get(path, ())] if node != path else []
        if path.startswith("skills/"):
            near += [f"docs/graph/nodes/op/{op}.md" for op in self.skill_ops(path)]
        return list(dict.fromkeys(near))

    @functools.cached_property
    def by_node_page(self) -> dict[str, str]:
        """A guide page's graph node page (a skill's SKILL.md to its node), where the graph links live."""
        return {page: node["page"] for node in self.graph["nodes"] for page in (node.get("locator"), node.get(
            "source")) if page and node.get("page") and page != node["page"]}

    @functools.cached_property
    def page_nodes(self) -> dict[str, dict[str, Any]]:
        """Each graph node by the pages that show it (its graph page and the file it describes)."""
        out: dict[str, dict[str, Any]] = {}
        for node in self.graph["nodes"]:
            for key in ("page", "locator"):
                if isinstance(node.get(key), str):
                    out.setdefault(node[key], node)
        return out

    def op_before_teacher(self, matches: list[dict[str, Any]], text: str) -> list[dict[str, Any]]:
        """A skill first, and one of its own operations just behind it: the operation is the answer when its written
        requests hold at least as much of the request as the skill's do (a request for one action), and the skill,
        which lists that operation, follows it."""
        lane = knowledge_index.asks()
        if lane is None or len(matches) < 2:
            return matches
        first = matches[0]
        name = PurePosixPath(first["path"]).stem if str(first.get("node", "")).startswith("skill:") else (
            PurePosixPath(first["path"]).parent.name if first["path"].endswith("/SKILL.md") else None)
        if not name:
            return matches
        share = lane.shares(text)
        teacher = max(share.get(f"skills/{name}/SKILL.md", 0), share.get(f"docs/graph/nodes/skill/{name}.md", 0))
        taught = self.skill_ops(f"skills/{name}/SKILL.md")
        for i, match in enumerate(matches[1:3], 1):
            node = str(match.get("node", ""))
            if node.startswith("op:") and node[3:] in taught and share.get(match["path"], 0) >= max(teacher, 1e-9):
                return [match, *matches[:i], *matches[i + 1:]]
        return matches

    def skill_ops(self, path: str) -> list[str]:
        """The explicit associations of this skill in the committed map. Never expand a dotted prefix."""
        skill = next((s["name"] for s in self.index["skills"] if s["path"] == path and path.endswith("/SKILL.md")), None)
        return sorted({name for op in self.index.get("ops", ()) if skill and skill in op.get("skills", ())
                       for name in (op["name"], op.get("family")) if name})

    @functools.cached_property
    def references(self) -> dict[str, set[str]]:
        # Citation titles can be shared. Preserve case in URL paths.
        refs: dict[str, set[str]] = defaultdict(set)
        for node in self.graph["nodes"]:
            if node["type"] == "op":
                for source in node.get("readings", ()):
                    refs[source["url"]].add(node["page"])
                    refs[source["name"].casefold()].add(node["page"])
        return refs

    def listing(self, kind: str | None, words: str | None) -> dict[str, Any]:
        if kind and kind not in KINDS:
            raise RenderRefusal("BAD_REQUEST", f"kind is one of {', '.join(KINDS)}")
        wanted = (words or "").lower().split()
        # Graph nodes join the list when asked for by kind or by words, so the bare list stays the short one.
        pool = [*self.rows, *(self.node_rows if kind == "node" or wanted else ())]
        pool = [row for row in pool if not kind or row["kind"] == kind]
        found = [row for row in pool
                 if all(word in f"{row['path']} {row['title']} {row['description']}".lower() for word in wanted)]
        text = (words or "").strip()
        refs = self.references.get(text if text.startswith("https://") else text.casefold()) if wanted else None
        cited = [row for row in pool if row["path"] in refs] if refs else []
        if len(found) > 1 and stems(" ".join(wanted)):
            found = ranked(found, wanted, need=0, limit=len(found))  # every match, best first
        if cited:
            found = cited + [row for row in found if row not in cited]
        answer = {"schema": "render.docs_list.v1", "start_here": self.index["start_here"],
                  "index": [MAP, INDEX], "guides": [shown(row) for row in found]}
        if wanted and not found:
            answer["candidates"] = [shown(row) for row in ranked(pool, wanted, replaces=self.replaces, floor=FLOOR)]
        if wanted:
            primary = answer["guides"] or answer.get("candidates", ())
            matches, skills = self.search.find(kind, " ".join(wanted), primary)
            if cited:
                # An upstream reference can describe a limitation. Its
                # presence grants no receipt or availability guarantee.
                hits = [{**shown(row), "matched": [text], "via": []} for row in cited]
                teachers = {p for row in cited for p in self.search.taught.get(row["title"].casefold(), ())}
                matched = [row for row in matches if row["path"] not in refs]
                if text.casefold() in self.search.exact and matched:
                    hits.insert(0, matched.pop(0))
                matches = (hits + matched)[:CANDIDATES]
                skills = list(dict.fromkeys(sorted(teachers, key=self.search.breadth) + skills))[:5]
            # Avoid reviving incidental lexical matches when the ranked
            # search abstained on a sentence. Literal listings stay intact.
            silenced = False
            if "candidates" in answer and (
                    (not kind and not matches and not skills and len(wanted) >= 5)
                    or (kind in (None, "node", "skill") and (
                        _KEEP_VOICE.search(text) or _DECLINED_VOICE.search(text) or _INQUIRY.search(text.casefold())
                        or (not kind and _off_topic(text.casefold()))
                        or _MISSING_MASK.search(text)
                        or (_PROVIDER_QUERY.search(text.casefold()) and _PROVIDER_TERMS.search(text.casefold()))))):
                answer["candidates"], silenced = [], True
            if answer.get("candidates") and _verification_only(kind, matches, text.casefold()):
                answer["candidates"] = _without_face_edits(answer["candidates"])
            if kind in (None, "skill"):
                matches, skills = self.search.with_context(text.casefold(), matches, skills)

            # A question about the working loop itself (what to decide first, how to compare versions, when to add
            # detail, where renders live) is answered by the loop page before anything the words also touch.
            # The concept lexicon: words people say for a thing the pages name another way. It widens the request
            # and never replaces it. An exact name keeps its answer, a request the search declines stays declined,
            # and a grid side the request's own words name keeps that name.
            low = text.casefold()
            declined = bool(kind or low in self.search.exact or _KEEP_VOICE.search(text) or _DECLINED_VOICE.search(
                text) or _INQUIRY.search(low) or _off_topic(low) or _MISSING_MASK.search(text) or (
                _PROVIDER_QUERY.search(low) and _PROVIDER_TERMS.search(low)) or (
                _PHYSICAL_LABEL.search(low) and not _PRODUCTION.search(low)))
            heard = [] if declined else self.lexicon.said(text)
            pages: list[dict[str, Any]] = []
            for group, phrase in heard:
                page = self.lexicon_pages.get(group.get("page") or "")
                if page and len(pages) < LEXICON_PAGES and all(page["path"] != m["path"] for m in pages):
                    own = next((m for m in matches if m["path"] == page["path"]), None)
                    pages.append({**(own or shown(page)), "matched": [*(own["matched"] if own else ()), phrase],
                                  "via": [*(own["via"] if own else ()), "lexicon"], "lexicon": phrase})
            # A page the search itself put first or second stays where the search put it.
            pages = [m for m in pages if m["path"] not in [own["path"] for own in matches[:2]]]
            if pages:
                # Below an exact match: an operation the search itself put first stays first, and so does its first
                # page when the lexicon heard one word only ("whoosh"). A phrase of two words or more is said on
                # purpose, and its page leads what the search found by loose words.
                keep = 1 if matches and (" " not in pages[0]["lexicon"]
                                         or str(matches[0].get("node", "")).startswith("op:")) else 0
                listed_first = {m["path"] for m in pages}
                rest = [m for m in matches if m["path"] not in listed_first]
                matches = [*rest[:keep], *pages, *rest[keep:]][:CANDIDATES]
            asked = _LOOP_QUESTION.search(text.casefold())
            row = next((r for r in self.rows if r["path"] == LOOP), None) if asked and kind in (None, "doc") else None
            if row:
                matches = [{**shown(row), "matched": [asked.group()], "via": []},
                           *(m for m in matches if m["path"] != LOOP)][:CANDIDATES]
            # The requests each page answers, written at build time, searched as words (no model needed). A
            # listing by kind, an exact name and a request the search declined (a question about consent,
            # providers or a missing input, whatever it matched) keep the word answer; an operation the search
            # routed to by two or more of the request's words keeps first place.
            if not kind and low not in self.search.exact and not (declined or silenced):
                sure = bool(matches) and str(matches[0].get("node", "")).startswith("op:") and len(
                    set(matches[0].get("matched", ()))) >= 2
                matches = knowledge_index.fuse_asks(matches, self.search.rows, text,
                                                    pinned=max(1 if row else 0, int(sure)), limit=CANDIDATES)
                matches = knowledge_index.walk(matches, self.search.rows, text, self.beside_pages,
                                               pinned=max(1 if row else 0, int(sure)), limit=CANDIDATES)
                if not row:
                    matches = self.op_before_teacher(matches, text)
            answer["matches"], answer["skills"] = matches, skills
            # The project type and the style a request names, and their cell. A lookup beside the ranked search:
            # it changes no match, and an entry is named only by a phrase it is known by.
            # One word heard alone names a grid entry only beside something the search found: "spreadsheet" is
            # not yet a batch of videos.
            heard = [(g, phrase) for g, phrase in heard if " " in phrase or matches]
            grid = self.grid.find(text, [(g["side"], g["is"]) for g, _ in heard if g.get("grid") == 1]) if not kind else None
            if grid:
                answer["grid"] = grid
                card = self.cell_card(grid)
                if card:  # read before making: the merged lesson, the proof of this combination and its checks
                    answer["grid"] = {**grid, "card": card}
            sim = self.sim_grid.find(text) if not kind else None
            widened = [(g["side"], g["is"]) for g, _ in heard if g.get("grid") == 2]
            if widened and not (sim and "project" in sim and "system" in sim):
                # The simulation grid takes the lexicon only for a whole cell: "water" alone is not a simulation.
                wide = self.sim_grid.find(text, widened)
                if wide and "project" in wide and "system" in wide:
                    sim = wide
            if sim and "system" in sim:  # a task type alone is not enough to call a request a simulation
                answer["sim_grid"] = sim
                card = self.cell_card(sim, "system")
                if card:
                    answer["sim_grid"] = {**sim, "card": card}
            # A request that names a whole cell is led by that cell's pages: the project type's skill, then the
            # style or system page. Of two cells, the one named by more of the words leads. An exact operation
            # name keeps its own answer, and the loop page, when asked for, stays first.
            lead, cell = self.grid_pages(grid, sim if sim and "system" in sim else None)
            # A cell named by two words only does not displace an operation the search put first. A project type
            # named alone, by two words or its whole name, leads when the search answered with pages, not with
            # an operation or with nothing.
            # A page the lexicon named counts as an operation does: two words of a cell do not displace it. A
            # project type only the lexicon named leads also when the search itself found nothing.
            first = matches[0] if matches else {}
            said_whole = " " in first.get("lexicon", "")
            # An operation only a second ranking offered (no word of the request matched it) holds nothing.
            an_op = str(first.get("node", "")).startswith("op:") and ("lexicon" not in first or said_whole) and bool(
                first.get("matched"))
            held = an_op or said_whole
            alone = next((a["project"] for a in (grid, sim) if lead and a and a.get("project", {}).get("path") ==
                          lead[0]["path"]), None)
            alone = alone and (len(alone["matched"]) >= 2 or alone.get("whole_name"))
            # A style named alone leads with its own page, when no simulation system is named beside it: by two
            # words, its whole name, the lexicon, or when the search itself put that style's graph entry first.
            style = grid.get("style") if grid and "project" not in grid and not sim else None
            if style and not (len(style["matched"]) >= 2 or style.get("whole_name") or style.get("lexicon") or str(
                    first.get("node", "")).startswith("style:" + PurePosixPath(style["path"]).stem)):
                style = None
            if text.casefold() not in self.search.exact and (
                    cell >= 3 or (cell and not held)
                    or ((matches or not declined) and not an_op and (alone or style))):
                named = {m["path"] for m in lead}
                rest = [m for m in matches if m["path"] not in named]
                keep = 1 if rest and row and rest[0]["path"] == LOOP else 0
                answer["matches"] = [*rest[:keep], *lead, *rest[keep:]][:CANDIDATES]
                if not keep and not cell and text.casefold() not in self.search.exact:
                    answer["matches"] = self.op_before_teacher(answer["matches"], text)
            listed = self.grid_list(text, grid) if not kind else None
            if listed:
                answer["grid_list"] = listed
            # A request that names a practised grid cell is answered by that cell's card and route, not a short list.
            carded = any((answer.get(key) or {}).get("card") for key in ("grid", "sim_grid"))
            if not kind and not carded and text.casefold() not in self.search.exact:
                choice = knowledge_index.short_list(answer["matches"], self.search.rows, self.page_nodes)
                if choice:
                    answer["short_list"] = choice
            # The fact store: a plain question gets the fact itself, its source and its page, beside the pages.
            store = knowledge_facts.load(str(self.top)) if not kind else None
            found = store.find(text, self.fact_entries(answer)) if store else []
            if found:
                answer["facts"] = found
        return answer

    @functools.cached_property
    def skill_entries(self) -> dict[str, str]:
        """Each project type's skill page, to its fact entry id (``project:<slug>``), across both grids."""
        out = {}
        for name in (GRID, GRID2):
            try:
                rows = json.loads(self.locate(name).read_bytes()).get("rows", ())
            except (OSError, ValueError):
                continue
            out.update({f"skills/{row['skill']}/SKILL.md": f"project:{row['slug']}" for row in rows})
        return out

    def fact_entries(self, answer: Mapping[str, Any]) -> list[str]:
        """The grid entries and operations a listing named, as fact entry ids: what a fact question is about."""
        skills = self.skill_entries
        entries = []
        for found in (answer.get("grid") or {}, answer.get("sim_grid") or {}):
            for side in ("project", "style", "system"):
                path = (found.get(side) or {}).get("path", "")
                stem = PurePosixPath(path).stem
                entry = skills.get(path) or {"style": f"style:{stem}", "system": f"column:{stem}"}.get(side)
                if path and entry:
                    entries.append(entry)
        for match in list(answer.get("matches") or ())[:2]:
            node = str(match.get("node", ""))
            if node.startswith(("op:", "style:")):
                entries.append(node)
            elif match.get("path") in skills:
                entries.append(skills[match["path"]])
        return list(dict.fromkeys(entries))

    def answer(self, kind: str | None, words: str | None, budget: Any = None, near: str | None = None) -> dict[str, Any]:
        """The listing; with ``budget`` (tokens) the short cards an agent reads instead, with a plan first; with
        ``near`` (a path) that page's typed neighbours as cards."""
        if budget in (None, "") and not near:
            return self.with_pipeline(self.listing(kind, words), words)
        try:
            limit = max(80, min(int(budget or 600), 4000))
        except (TypeError, ValueError):
            raise RenderRefusal("BAD_REQUEST", "budget is a number of tokens, 80 to 4000") from None
        if near:
            target = near if near in self.search.rows else self.by_node_page.get(near)
            if not target or target not in self.search.rows:
                raise RenderRefusal("NOT_FOUND", f"{near} is not a page docs_list names", 404)
            out = knowledge_index.neighbours(target, self.search.links, self.search.rows, limit)
            out["path"] = near
            return out
        listed = self.with_pipeline(self.listing(kind, words), words)
        out = knowledge_index.cards(listed, self.search.links, limit, self.skill_ops, self.search.rows)
        if listed.get("pipeline"):
            out["plan"] = {"pipeline": listed["pipeline"], **out.get("plan", {})}
        return out

    @functools.cached_property
    def pipeline_pointers(self) -> dict[str, Any]:
        """``docs/index/pipeline-pointers.json``: the production pipeline each project type and style follows."""
        try:
            return json.loads(self.locate(PIPELINE_POINTERS).read_text(encoding="utf-8"))
        except OSError:
            return {}

    @functools.cached_property
    def pipeline_phrases(self) -> tuple[dict[str, list[tuple[str, ...]]], dict[str, float], dict[str, dict[str, Any]]]:
        """What each production kind is asked for by, read from its pipeline row: its name, slug, aliases and the
        phrasings customers use (``asks``) as word sequences, and its typical words and deliverables (``words``) as
        one-word phrases; then how much each word tells the kinds apart (a word in many kinds' phrases weighs
        little, a word asking for any production nothing); and each kind's row."""
        try:
            rows = [json.loads(line) for line in self.locate(PIPELINES).read_text(encoding="utf-8").splitlines() if line]
        except OSError:
            return {}, {}, {}
        phrases: dict[str, list[tuple[str, ...]]] = {}
        for row in rows:
            texts = (row["name"], row["kind"].replace("-", " "), *row.get("aliases", ()), *row.get("asks", ()),
                     *row.get("words", ()))
            seqs = {_grid_sequence(t) for t in texts}
            phrases[row["kind"]] = [q for q in seqs if set(q) - _GRID_GENERIC]
        weight = _phrase_weights(phrases)
        return phrases, weight, {row["kind"]: row for row in rows}

    @functools.cached_property
    def pipeline_pages(self) -> tuple[dict[str, frozenset[str]], dict[str, float]]:
        """Each production kind's page vocabulary: the words of its own pipeline page (``docs/pipelines/<kind>.md``),
        and how much each tells the kinds apart. A word counts only when at most ``PAGE_SHARED`` kinds' pages use it,
        so the stage words every pipeline shares ("story", "edit", "grade") say nothing."""
        phrases = self.pipeline_phrases[0]
        bags = {}
        for kind in phrases:
            try:
                text = self.locate(f"docs/pipelines/{kind}.md").read_text(encoding="utf-8")
            except OSError:
                continue
            bags[kind] = frozenset(_grid_sequence(text)) - _GRID_GENERIC
        return bags, _page_weights(bags)

    def brief_kinds(self, words: str | None, discount: frozenset[str] = frozenset()) -> list[tuple[float, str]]:
        """The production kinds a brief asks for, best first, scored against each kind's own vocabulary: the weight
        of the words of every one of its phrases (name, aliases, customer phrasings, typical words) the brief says in
        order, at most one other word between two of its words (each word counted once), one more for a phrase of
        two or more words, since it names the kind more surely than its words apart; then ``PAGE_WORD`` of the
        weight of each other brief word its own page uses and few other kinds' pages do. Only kinds scoring 2 or
        more are listed. A word in ``discount`` counts ``KIND_SHARE`` of its weight."""
        phrases, weight, rows = self.pipeline_phrases
        bags, page = self.pipeline_pages
        said = _grid_sequence(words or "")
        # The kind's own name said whole ("a music video", "a commercial") names it outright.
        named = {kind: NAMED for kind, row in rows.items()
                 if (seq := tuple(w for w in _grid_sequence(row["name"]) if w not in _GRID_GENERIC))
                 and _heard(seq, said)}
        scored = _vocabulary_scores(said, phrases, weight, bags, page, discount=discount, bonus=named)
        # A kind's ``not_when`` phrases say it is not what is made ("a cartoon" is no live-action film): a brief that
        # says one and none of the kind's own phrases of two or more words ("real actors") does not ask for it, so
        # its own medium, or else its style, decides.
        vetoed = {kind for kind, row in rows.items()
                  if any(_heard(_grid_sequence(x), said) for x in row.get("not_when", ()) if _grid_sequence(x))
                  and not any(len(q) >= 2 and _heard(q, said) for q in phrases.get(kind, ()))}
        return [(v, k) for v, k in scored if k not in vetoed]

    def style_phrase_words(self, words: str | None) -> frozenset[str]:
        """The words of every style phrase of two or more meaningful words the brief says ("a dusty home movie",
        "store camera views"): they describe how it looks, so they say less about what is made. A phrase a kind
        the brief says is also known by ("stop motion", "a music video") stays the kind's."""
        phrases, weight, _, _ = self.style_vocabulary
        said = _grid_sequence(words or "")
        kinds = [set(q) for seqs in self.pipeline_phrases[0].values() for q in seqs if len(q) >= 2 and _heard(q, said)]
        return frozenset(w for seqs in phrases.values() for q in seqs
                         if sum(1 for w in set(q) if weight.get(w, 0.0) > 0) >= 2 and _heard(q, said)
                         and not any(set(q) <= k for k in kinds) for w in q)

    @functools.cached_property
    def style_vocabulary(self) -> tuple[dict[str, list[tuple[str, ...]]], dict[str, float],
                                        dict[str, frozenset[str]], dict[str, float]]:
        """Each style's own vocabulary, as ``pipeline_phrases`` and ``pipeline_pages`` hold a kind's: its name,
        slug and aliases (grid.json's, its page's front matter and its Chinese names) as phrases; its page's title,
        description and sub-looks (each one's name, first sentence and the names it is also called) as words."""
        try:
            grid = json.loads(self.read(GRID))
        except (RenderRefusal, ValueError):
            return {}, {}, {}, {}
        zh = knowledge_index.names_zh()
        phrases, bags = {}, {}
        for column in grid["columns"]:
            slug = column["slug"]
            path = self.style_paths.get(slug)
            head, body = _style_page(self.locate(path).read_text(encoding="utf-8") if path and
                                     self.locate(path).is_file() else "")
            texts = (column["name"], slug.replace("-", " "), *column.get("aliases", ()),
                     *head.get("aliases", ()), *zh.get(f"style:{slug}", ()))
            phrases[slug] = [q for q in {_grid_sequence(t) for t in texts} if set(q) - _GRID_GENERIC]
            bags[slug] = frozenset(_grid_sequence(" ".join((head.get("title", ""), head.get("description", ""),
                                                            body)))) - _GRID_GENERIC
        return phrases, _phrase_weights(phrases), bags, _page_weights(bags)

    @functools.cached_property
    def style_descriptions(self) -> tuple[dict[str, frozenset[str]], dict[str, float]]:
        """Each style's plain description (its page's title and description) as words, and how much each tells the
        styles apart: what a person says when they describe the look without knowing its name."""
        bags = {}
        for slug in self.style_vocabulary[0]:
            path = self.style_paths.get(slug)
            head, _ = _style_page(self.locate(path).read_text(encoding="utf-8") if path and
                                  self.locate(path).is_file() else "")
            bags[slug] = frozenset(_grid_sequence(" ".join((head.get("title", ""), head.get("description", ""))))) \
                - _GRID_GENERIC - _DURATION_WORDS
        return bags, _page_weights(bags)

    def brief_styles(self, words: str | None, kind: str | None = None) -> list[tuple[float, str]]:
        """The styles a brief asks for, best first, scored as ``brief_kinds`` scores kinds, against each style's own
        vocabulary (``style_vocabulary``): a style's sub-look words count only beside one of its own phrases, its
        plain description's words (``style_descriptions``) also without one, when the brief says at least
        ``DESCRIBED`` of them. With ``kind``, the brief's words that kind's own phrases hold count ``KIND_SHARE``
        for a style: they say what is made ("my footage", "a Japanese animation"), and the style is what the brief
        says beyond them."""
        phrases, weight, bags, page = self.style_vocabulary
        described, described_weight = self.style_descriptions
        said = _grid_sequence(words or "")
        owned = frozenset(w for q in self.pipeline_phrases[0].get(kind, ()) for w in q) & frozenset(said)
        return _vocabulary_scores(said, phrases, weight, bags, page, need_phrase=True,
                                  described=(described, described_weight), discount=owned)

    def with_style(self, answer: dict[str, Any], words: str | None, kind: str | None = None) -> dict[str, Any]:
        """The style a brief asks for, decided by its own vocabulary (``brief_styles``) beside the grid's phrase
        lookup. The grid hears a style from any one cue in a bag of words ("big eyes", "a kid", "a neon sign"), so it
        decides only when the vocabulary heard nothing, or when its style scores at least the vocabulary's first:
        otherwise the vocabulary's first, which weighs every phrase and page word the brief says, is the style.
        When a second style scores within
        ``CLOSE_KINDS`` of the first, ``also`` names it: the brief fits both, and the customer decides."""
        heard = self.brief_styles(words, kind)
        if not heard:
            return answer
        grid = dict(answer.get("grid") or {})
        found = grid.get("style")
        have = PurePosixPath(found["path"]).stem if found else None
        score = dict((slug, value) for value, slug in heard)
        top_value, top = heard[0]
        if found and have != top and score.get(have, 0.0) < top_value:
            found = None
        if not found and top in self.style_paths:
            names = {column["slug"]: column["name"] for column in json.loads(self.read(GRID))["columns"]}
            style = {"name": names.get(top, top), "path": self.style_paths[top], "matched": [], "via": "vocabulary"}
            grid["style"] = found = style
            have = top
        if found and len(heard) > 1:
            rest = [(value, slug) for value, slug in heard if slug != have and slug in self.style_paths]
            if rest and rest[0][0] >= CLOSE_KINDS * score.get(have, 0.0) > 0:
                grid["style"] = {**found, "also": self.style_paths[rest[0][1]]}
        if grid:
            answer["grid"] = grid
        return answer

    def with_pipeline(self, answer: dict[str, Any], words: str | None) -> dict[str, Any]:
        """The production pipeline an answer belongs to, and which of its stages the request is, beside the matches
        (it changes no match): the kind the brief's own words ask for (``brief_kinds``) first; when two kinds score
        within ``CLOSE_KINDS`` of each other, ``also`` names the second and ``ask`` the question that tells them
        apart. Only a brief that asks for no kind falls to the style's pipeline, then the project type's; with neither, the first pipeline page the matches name when the request
        asks how a production is run. ``stage`` is ``whole`` or the stage ids of that pipeline the project type is."""
        point = self.pipeline_pointers
        if not point:
            return answer
        heard = self.brief_kinds(words, self.style_phrase_words(words))
        answer = self.with_style(answer, words, heard[0][1] if heard else None)
        grid = answer.get("grid") or {}
        project = (grid.get("project") or {}).get("skill", "").removeprefix("render-box-")
        style = PurePosixPath((grid.get("style") or {}).get("path", "")).stem
        by_project = (point.get("projects") or {}).get(project)
        by_style = (point.get("styles") or {}).get(style)
        kind = heard[0][1] if heard else (by_style or by_project or {}).get("pipeline")
        if kind:
            stages = by_project["stages"] if by_project and by_project["pipeline"] == kind else ["whole"]
            answer["pipeline"] = {"path": f"docs/pipelines/{kind}.md", "stage": stages,
                                  **({"project_pipeline": f"docs/pipelines/{by_project['pipeline']}.md"}
                                     if by_project and by_project["pipeline"] != kind else {})}
            if len(heard) > 1 and heard[1][0] >= CLOSE_KINDS * heard[0][0]:
                rows = self.pipeline_phrases[2]
                other = heard[1][1]
                answer["pipeline"]["also"] = f"docs/pipelines/{other}.md"
                answer["pipeline"]["ask"] = (f"The brief fits both {rows[kind]['name']} and {rows[other]['name']}. "
                                             f"Ask the customer: {rows[kind]['confirm']} If not: {rows[other]['confirm']}")
            if not heard:
                answer["pipeline"]["by"] = "style" if by_style else "project"
            return answer
        asked = stems(words or "") & PRODUCTION_WORDS
        first = next((m for m in answer.get("matches") or () if str(m.get("node", "")).startswith("pipeline:")), None)
        if asked and first:
            answer["pipeline"] = {"path": self.beside.get(first["path"], [first["path"]])[0], "stage": ["whole"]}
        return answer

    def get(self, path: str | None) -> dict[str, Any]:
        path = path or SHORT_MAP
        data = self.read(path)
        suffix = PurePosixPath(path).suffix
        answer = {"schema": "render.docs_get.v1", "path": path, "media_type": MEDIA_TYPES.get(suffix, "text/plain"),
                  "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "text": data.decode("utf-8"),
                  "files": self.beside.get(path, [])}
        if path.endswith("/SKILL.md") and any(s["path"] == path for s in self.index["skills"]):
            answer["skill_ops"] = self.skill_ops(path)
        if path in self.styles:
            answer["style"] = self.styles[path]
        return answer


def shown(row: dict[str, Any]) -> dict[str, Any]:
    """A row as the listing returns it: without the secondary text it was searched by."""
    return {k: v for k, v in row.items() if k != "more"}


@functools.lru_cache(maxsize=32768)
def stems(text: str) -> frozenset[str]:
    """The content words of ``text``, lower-cased and crudely stemmed, so a brief in a reader's own words meets a
    guide written in other forms of the same words. Remembered per text: the guides never change while a process
    runs, so each row is stemmed once."""
    out = set()
    for word in "".join(c if c.isalnum() else " " for c in text.lower()).split():
        if len(word) < 3 or word in STOPWORDS:
            continue
        for end in ("ing", "ies", "es", "ed", "s"):
            if word.endswith(end) and len(word) - len(end) >= 3:
                word = word[: -len(end)] + ("y" if end == "ies" else "")
                if end in ("ing", "ed") and word[-1] == word[-2] and word[-1] not in "aeioulsz":
                    word = word[:-1]  # spinning, spinned -> spin
                break
        out.add(word)
    return frozenset(out)


#: What a word of a kind's or a style's own page counts beside its named phrases: a page word says less.
PAGE_WORD = 0.5
#: A style's plain description counts without one of its phrases when the brief says at least this many of its words.
DESCRIBED = 2
#: Words of a length of time ("a sixty-second spot"): a style's description that uses one ("12 frames a second")
#: is not described by a brief's running time.
_DURATION_WORDS = frozenset("second seconds minute minutes hour hours frame frames".split())
#: A brief word the decided kind's own phrases hold counts this share of its weight for a style, and a word of a
#: style phrase the brief says this share for a kind.
KIND_SHARE = 0.5
#: What the kind's own name said whole adds to its score: the brief names it outright.
NAMED = 2.0
#: A page word tells kinds or styles apart only when at most this many of their pages use it.
PAGE_SHARED = 3
#: Words of a phrase that name nothing ("an ad for our brand"): they weigh nothing and make no phrase longer.
_FUNCTION_WORDS = frozenset("our ours us his her him hers they their new some all every just very really".split())


def _phrase_weights(phrases: Mapping[str, Sequence[tuple[str, ...]]]) -> dict[str, float]:
    """How much each phrase word tells the entries apart: a word in many entries' phrases weighs little, a word
    asking for any production nothing."""
    users: dict[str, set[str]] = defaultdict(set)
    for name, seqs in phrases.items():
        for seq in seqs:
            for w in seq:
                users[w].add(name)
    total = len(phrases) or 1
    return {w: 0.0 if w in _GRID_GENERIC or w in _FUNCTION_WORDS or w in PRODUCTION_WORDS or stems(w) & PRODUCTION_WORDS
            else math.log(1 + total / len(ks)) for w, ks in users.items()}


def _page_weights(bags: Mapping[str, frozenset[str]]) -> dict[str, float]:
    """The page words that tell entries apart (used by at most ``PAGE_SHARED`` pages), each weighed by how few use it."""
    users: dict[str, int] = defaultdict(int)
    for bag in bags.values():
        for w in bag:
            users[w] += 1
    total = len(bags) or 1
    return {w: math.log(1 + total / n) for w, n in users.items()
            if n <= PAGE_SHARED and len(w) > 2 and not w.isdigit() and w not in PRODUCTION_WORDS
            and w not in _FUNCTION_WORDS}


def _han_said(phrase: tuple[str, ...], said: tuple[str, ...]) -> bool:
    """A Chinese or Japanese phrase, read as overlapping character pairs, is said when its pairs that do not straddle
    a word (every other pair, and the last) come in order, each within a few pairs of the one before: 日本动画 is
    heard in 日本电视动画, where the pair 本动 never occurs."""
    chunks = [*phrase[0::2], *((phrase[-1],) if len(phrase) % 2 == 0 else ())]
    for start in (i for i, w in enumerate(said) if w == chunks[0]):
        at = start
        for chunk in chunks[1:]:
            nxt = next((j for j in range(at + 1, min(at + 5, len(said))) if said[j] == chunk), None)
            if nxt is None:
                break
            at = nxt
        else:
            return True
    return False


def _heard(phrase: tuple[str, ...], said: tuple[str, ...]) -> bool:
    if len(phrase) >= 2 and all(_HAN_RUN.fullmatch(w) and len(w) == 2 for w in phrase) and all(
            a[1] == b[0] for a, b in zip(phrase, phrase[1:])):
        return _han_said(phrase, said)
    return _said_near(phrase, said)


def _vocabulary_scores(said: tuple[str, ...], phrases: Mapping[str, Sequence[tuple[str, ...]]],
                       weight: Mapping[str, float], bags: Mapping[str, frozenset[str]],
                       page: Mapping[str, float], need_phrase: bool = False,
                       described: tuple[Mapping[str, frozenset[str]], Mapping[str, float]] | None = None,
                       discount: frozenset[str] = frozenset(),
                       bonus: Mapping[str, float] | None = None) -> list[tuple[float, str]]:
    """Each entry's score for a brief against its own phrases and page words (see ``Guides.brief_kinds``), best
    first; only entries scoring 2 or more. With ``need_phrase``, page words count only for an entry one of whose
    own phrases the brief says: a long page shares words with any brief by chance. ``described`` (bags and their
    weights) are words that count without a phrase, when the brief says at least ``DESCRIBED`` of them; a word in
    ``discount`` counts ``KIND_SHARE`` of its weight in the order, though the entry is listed when it would score 2
    or more without the discount; ``bonus`` adds to an entry's score."""
    words, out = frozenset(said), []
    for name, seqs in phrases.items():
        whole = _entry_score(name, seqs, said, words, weight, bags, page, need_phrase, described, {}) + \
            (bonus or {}).get(name, 0.0)
        if whole < 2.0:
            continue
        score = _entry_score(name, seqs, said, words, weight, bags, page, need_phrase, described,
                             {w: KIND_SHARE for w in discount}) + (bonus or {}).get(name, 0.0) if discount else whole
        out.append((round(score, 2), name))
    return sorted(out, key=lambda r: (-r[0], r[1]))


def _entry_score(name: str, seqs: Sequence[tuple[str, ...]], said: tuple[str, ...], words: frozenset[str],
                 weight: Mapping[str, float], bags: Mapping[str, frozenset[str]], page: Mapping[str, float],
                 need_phrase: bool, described: tuple[Mapping[str, frozenset[str]], Mapping[str, float]] | None,
                 share: Mapping[str, float]) -> float:
    """One entry's score for ``_vocabulary_scores``, each word in ``share`` counted at that share."""
    discount = frozenset(share)
    heard = [q for q in seqs if _heard(q, said)]
    counted = set().union(*heard) if heard else set()
    # A phrase of two or more meaningful words adds one, once per phrase that no longer heard phrase holds.
    long = [set(q) for q in heard if sum(1 for w in set(q) if weight.get(w, 0.0) > 0) >= 2]
    score = sum(weight.get(w, 0.0) * share.get(w, 1.0) for w in counted) + \
        sum(1 for q in long if not any(q < o for o in long) and not q <= discount)
    if described:
        plain = (words & described[0].get(name, frozenset())) - counted
        plain = {w for w in plain if described[1].get(w, 0.0) > 0}
        if len(plain) >= DESCRIBED:
            score += PAGE_WORD * sum(described[1][w] * share.get(w, 1.0) for w in plain)
            counted = counted | plain
    if heard or not need_phrase:
        score += PAGE_WORD * sum(page.get(w, 0.0) * share.get(w, 1.0)
                                 for w in (words & bags.get(name, frozenset())) - counted)
    return score


def _style_page(text: str) -> tuple[dict[str, Any], str]:
    """A style page's front matter (title, description, aliases) and the words of its sub-looks: each one's name,
    first sentence and the names it is also called."""
    head: dict[str, Any] = {}
    if text.startswith("---"):
        for line in text.split("---", 2)[1].splitlines():
            key, _, value = line.partition(":")
            if key.strip() in ("title", "description"):
                head[key.strip()] = value.strip()
            elif key.strip() == "aliases":
                head["aliases"] = [a.strip() for a in value.split(",") if a.strip()]
    subs = []
    for line in text.splitlines():
        m = re.match(r"- \*\*(.+?)\*\*\s*(.*)", line)
        if m:
            rest = m.group(2).split("Differs by:")[0]
            first = rest.split(". ")[0]
            also = re.search(r"Also called ([^.]+)\.", rest)
            subs.append(" ".join((m.group(1), first, also.group(1) if also else "")))
    return head, " ".join(subs)


#: A second kind scoring at least this share of the first is named beside it, with the question that decides.
CLOSE_KINDS = 0.75

#: Words that ask how a production is run, stage by stage: with one of them, an answer names its pipeline page.
PRODUCTION_WORDS = stems("pipeline pipelines production produce studio stages department departments process workflow "
                         "schedule greenlight greenlighting step by step walkthrough")


def ranked(rows: list[dict[str, Any]], wanted: list[str], need: int = 2, limit: int = CANDIDATES,
           replaces: Mapping[str, frozenset[str]] | None = None, floor: float = 0.0) -> list[dict[str, Any]]:
    """The guides and nodes that best share the request's words, best first, on one score. Each shared word counts
    by how rare it is among the rows (a word every row uses counts almost nothing), a word in the title counts half
    again, and a row must share at least ``need`` words (or the only one). The sum is divided by the square root of the
    row's length against the mean (``LENGTH``), so a long node does not win by having more words to hit, and an engine
    guide's score is weighted by ``GUIDE_WEIGHT``. When the brief asks for a replacement (``REPLACING``), a node also
    takes the score of the best-scoring thing it replaces. A skill is one answer, its guide, at the better of its guide's
    and its node's score. A row's secondary text (``more``: an operation's full guidance) matches too, each such word at
    ``MORE`` of its weight, without making the row longer. With a ``floor``, nothing answers a brief when no row holds
    that share of its word weight, or when at least ``UNKNOWN`` of its words appear in no row at all: an index that
    has no answer says so. Deterministic: ties go by path."""
    want = stems(" ".join(wanted))
    if not want:
        return []
    need = min(need, len(want))
    bags = [(row, stems(row["title"]), stems(f"{row['path']} {row['title']} {row['description']}"),
             stems(row.get("more") or "")) for row in rows]
    used = {w: sum(1 for _, _, body, more in bags if w in body or w in more) for w in want}
    unknown = sum(1 for w in want if not used[w])
    if floor and (unknown == len(want) or unknown >= max(2, UNKNOWN * len(want))):
        return []  # a brief whose words this index does not use is not about it
    weight = {w: math.log((len(bags) + 1) / (1 + used[w])) for w in want}
    total = sum(weight[w] for w in want if used[w]) or 1.0  # a typo or a word no page uses cannot be matched
    if max(((sum(weight[w] for w in want & body) + MORE * sum(weight[w] for w in (want & more) - body)) / total
             for _, _, body, more in bags), default=0.0) < floor:
        return []
    mean = sum(len(body) for _, _, body, _ in bags) / len(bags)
    own: dict[str, tuple[float, dict[str, Any]]] = {}
    for row, title, body, more in bags:
        hits = want & body
        extra = (want & more) - body
        if len(hits | extra) >= need:
            value = sum(weight[w] for w in hits) + 0.5 * sum(weight[w] for w in hits & title) + \
                MORE * sum(weight[w] for w in extra)
            value *= (GUIDE_WEIGHT if row.get("kind") != "node" else 1.0) / (max(len(body), 1) / mean) ** LENGTH
            own[row["path"]] = (value, row)
    score = {path: value for path, (value, _) in own.items()}
    if replaces and want & stems(REPLACING):
        for path in own:
            score[path] += max((own[q][0] for q in replaces.get(path, ()) if q in own), default=0.0)
    for path, (_, row) in list(own.items()):
        guide = f"skills/{row['title']}/SKILL.md" if row.get("type") == "skill" else None
        if guide in own:
            score[guide] = max(score[guide], score.pop(path))
            del own[path]
    order = sorted(((-round(score[path], 9), path, row) for path, (_, row) in own.items()), key=lambda t: t[:2])
    return [row for _, _, row in order][:limit]


# Keep the literal listing contract. Search also indexes the text behind it, normalises vocabulary and follows
# typed links. Terms and scores stay local to the immutable public corpus. No request is sent to a model.
_WORDS = re.compile(r"[^\W_]+")
_IGNORED = STOPWORDS | set("please help need find using would like could should which where does".split())
_CONCEPTS = (
    "audio sound soundtrack", "speech spoken dialogue dialog", "transcribe transcription transcript",
    "subtitle caption", "dubbing dub adr", "mocap retargeting", "rigging rig skeleton skeletal",
    "simulate simulation physics", "image picture photo", "movie film video", "mesh geometry",
    "material shader", "color colour", "center centre", "license licence", "remove removal erase",
    "segment segmentation cutout matte masking", "upscale upscaling superresolution",
    "render rendering", "verify validate verification validation check verifier", "measure measurement score",
    "require requirement", "compare comparison match", "replace replacement alternative substitute",
    "animate animation animated", "reconstruct reconstruction",
    "clone cloning cloned", "swap swapping swapped", "align alignment aligned",
    "orchestra orchestral orchestration", "synth synthesizer synthesiser",
    "compose composing composition", "sample sampling sampler sampled", "melody melodic",
    "instrument instrumentation", "chop chopping chopped", "sequence sequencing sequencer",
)
_SYNONYM = {word: group.split()[0] for group in _CONCEPTS for word in group.split()}


_PHRASES = {"motion capture": "mocap", "motion tracking": "tracking", "voice over": "voiceover",
            "depth of field": "dof", "lip sync": "lipsync", "super resolution": "superresolution",
            "high dynamic range": "hdr", "point cloud": "pointcloud", "three dimensional": "3d",
            "sound effects": "sfx", "inverse kinematics": "ik", "forward kinematics": "fk"}
_PHRASE = re.compile(r"\b(?:" + "|".join(_PHRASES) + r")\b")


def _alias_key(text: str) -> str:
    """Treat case, hyphens and extra spaces alike for curated graph aliases."""
    return " ".join(_WORDS.findall(text.casefold()))


#: A one-letter head joined by a hyphen ("b-roll", "x-ray", "e-commerce") is a word of its own: it is kept whole
#: beside its tail, which a single letter alone would otherwise leave as the only word.
_LETTER_COMPOUND = re.compile(r"\b([^\W\d_])-([^\W\d_]{2,})")


def _terms(text: str) -> dict[str, str]:
    """A distinct concept casts one vote. Keep the reader's spelling for the explanation."""
    result = {}
    words = " ".join(_WORDS.findall(_LETTER_COMPOUND.sub(r"\1\2 \2", text.casefold())))
    for word in _PHRASE.sub(lambda m: _PHRASES[m.group()], words).split():
        if len(word) < 2 or word in _IGNORED:
            continue
        singular = word
        if word not in _SYNONYM and len(word) > 4 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
            singular = word[:-1]
        result.setdefault(_SYNONYM.get(singular, singular), word)
    return result


# Match a distinctive name or a subject and an action together. This helps with an
# ambiguous word such as "bank", "score", "clone" or "face". Include unspaced Chinese
# text and keep the user's words in the explanation. Each route needs an installed file.
_TOPICS = {
    "identity/portrait_matte.py": (
        "modnet 人像抠图 人像分割 头发抠图 发丝抠图",
        "portrait hair headshot person silhouette 人像 发丝 头发 人物",
        "matte matting cutout alpha extraction foreground 抠图 提取 透明 前景"),
    "identity/face_swap.py": (
        "faceswap 换脸 人脸替换 人脸一致性 人脸对齐 身份对齐 角色一致性",
        "face facial portrait likeness actor performer cast person eyes 人脸 人像 演员 面部 脸部 角色",
        "swap replace donor transfer match alignment align compare consistency drift recognizable continuity "
        "same stunt stand 眼睛 换脸 替换 对齐 一致 漂移 相似 同一 匹配"),
    "identity/voice_clone.py": (
        "openvoice 变声 声音克隆 语音克隆 人声克隆 音色转换 音色迁移 声纹匹配",
        "voice speaker timbre dub dubbed speech dialogue narrator voiceover 声音 声线 音色 声纹 配音 台词",
        "clone cloning transfer conversion convert change copy match reference timing sound identity speaker "
        "克隆 参考 模仿 转换 替换 换成 迁移 匹配 保留 节奏"),
    "identity/voice_nano.py": (
        "chatterbox 参考音频 语音合成 文本转语音",
        "voice speech wav tts speaker 声音 语音 音频 录音",
        "script text english synthesize synthesise watermark read tts 文本 朗读 合成 英文 文字 台词"),
    "sound-synthesis/compose.py": (
        "配乐 音乐创作 音乐制作 音乐合成 编曲 电子乐 电子音乐 管弦乐 交响乐 合成器",
        "music string strings synth synthesizer orchestra orchestral chord melody electronic midi bass "
        "乐曲 音乐 旋律 弦乐 和弦 乐器",
        "compose composition production arrange arrangement midi bar bars cue progression track write synth "
        "orchestral score voicing edit 小节 作曲 编写 编曲 写作 制作 生成 混合"),
    "sound-synthesis/amt.py": (
        "旋律续写 旋律补全 音符补全",
        "music piano melody chord midi bar bars musical phrase 音乐 钢琴 旋律 音符 乐谱",
        "infill anticipatory missing empty fill continuation gap middle interpolate answering complete extend 续写 补全 缺失 空缺 填充"),
    "sound-synthesis/sample_bank.py": (
        "sfz 采样乐器 采样器 采样库",
        "sample samples sampling recording recordings piano keyboard wav instrument 音频 采样 钢琴 录音",
        "layer layered bank velocity playable map key keys instrument pitched keyboard loud soft mapping "
        "力度 乐器 键盘 音色 分层 可弹奏"),
    "sound-synthesis/score_review.py": (
        "music21 调性分析 音符比对 乐谱校验",
        "music musical piece score note notes midi transcription pitch onset 乐谱 曲子 音乐 音符 音高",
        "accuracy accurately transcription compare comparison precision recall evaluate key disagree errors "
        "tonality verify review 调性 识别 核对 转录 校验 比对"),
}


def _topic_matches(query: str, words: set[str], columns: tuple[str, ...]) -> list[str]:
    def hits(column):
        return [w for w in column.split() if (w in words if w.isascii() else w in query)]

    named, subject, action = map(hits, columns)
    if named or (subject and action and len(set(subject + action)) >= 2):
        return list(dict.fromkeys(named + subject + action))
    return []


# Natural instructions can omit indexed names. Require evidence from every
# column. Never infer an operation from a subject (or a shared verb) alone.
_BRIEFS = (
    ('audio.transcribe', 'voice samples|voice clips|speech samples|spoken take|录音|人声', 'transcribe|transcription|转写|听写'),
    ('audio.clean', 'recording|voice clips|voice samples|spoken take|录音|人声', 'hiss|hum|background noise|denoise|降噪|去噪'),
    ('audio.voice_convert',
     'spoken take|spoken recording|recorded speech|voice clip|vocal take|dialogue|录音|人声',
     'sound like|sound more like|match the voice|match the speaker|像另一个人|换成', 'make|change|transform|convert|transfer|改成|转换|变成|替换|让',
     'timing|delivery|pauses|rhythm|cadence|performance|停顿|节奏|语速'),
    ('audio.speaker_match',
     'voice clips|audio clips|voices|voice samples|speech samples|人声样本',
     'voice similarity|same speaker|same voice|speaker similarity|同一说话人'),
    ('motion.retarget',
     'skeleton|armature|rig|骨架|骨骼',
     'motion|animation|dance|动作|动画',
     'different skeleton|another rig|another character|另一套|另一个角色|不同骨架|目标骨骼'),
    ('video.camera_solve',
     'camera|lens|相机|摄影机',
     'focal length|extrinsics|orientation|焦距|外参|朝向',
     'recover|estimate|calibrate|solve|反求|反推|标定|估算'),
    ('measure.trajectory',
     'measured path|reference path|实测路径|观测路径|参考路径',
     'predicted path|candidate path|预测路径|候选路径|仿真路径',
     'deviation|error|distance|误差|偏差|距离'),
    ('media.probe',
     'file|movie|clip|footage|文件|素材',
     'codec|codecs|bitrate|编码器|码率',
     'frame rate|duration|resolution|帧率|分辨率|时长'),

    # Model fitting, simulation, control and geometry.
    ('physics.control',
     'gripper|actuator|robot|simulated|robotic arm|end effector|mjcf|mujoco|夹爪|机械手|末端执行器|机械臂|执行器|仿真',
     'motor input|motor command|电机指令|反馈控制|feedback|closed loop|controller|contact force|feedback loop|contact readings|joint torque|force sensor|torque sensor|反馈|闭环|控制器|受力|触觉|接触力',
     'step|steps|policy|control|per tick|每步|一步|迭代|策略|实时|逐步'),
    ('physics.batch',
     'mujoco|mjcf|robot|gripper|rigid body|physics|initial states|机械手|刚体|物理仿真|机械臂|夹爪|初始状态',
     'parallel|batched|batch|many simulations|vectorized|并行|批量|多组|同时模拟',
     'gpu|rollouts|initial conditions|initial velocities|initial poses|starting positions|starting states|starting poses|状态向量|初始速度|初始角度|初始姿态|多次仿真'),
    ('physics.fit',
     'damping|friction|stiffness|joint inertia|mass distribution|joint parameters|阻尼|摩擦|刚度|惯量|关节参数',
     'fit|estimate|identify|infer|calibrate|recover|辨识|反算|反推|估计|估算|标定|拟合|反求'),
    ('physics.measure',
     'saved state|simulation run|simulation results|simulation trace|rows npz|rollout|仿真结果|仿真轨迹|仿真记录|模拟轨迹',
     'measure|remeasure|recompute|evaluate|metrics|calculate|测量|测一下|重算|计算|指标|重新评估',
     'existing|without stepping|no rerun|reuse|again|offline|已有|原来|之前|保存|无需重跑|不重跑'),
    ('measure.trajectory',
     'trajectory|trajectories|tracked path|motion path|轨迹|运动路径|运动路线',
     'deviation|deviates|error|compare|displacement|score|偏差|偏离|误差|对比|打分|打个分',
     'target|reference|desired|planned|actual|目标|参考|计划|实际|预定'),
    ('mesh.collision',
     'mesh|obj|stl|triangles|concave|网格|三角面|多边形|凹形',
     'collider|collision|convex decomposition|convex hulls|碰撞体|碰撞网格|碰撞几何|凸分解|凸包'),
    ('measure.mesh_match',
     'mesh|meshes|surfaces|网格|模型表面',
     'geometric deviation|shape error|chamfer distance|hausdorff distance|surface error|几何偏差|形状误差|表面距离'),
    ('real2sim.fit_pose',
     'point cloud|reference points|scanned points|scan points|point set|点云|参考点|扫描点|对应点',
     'fit|alignment|align|register|snap|line up|lines up|match|对齐|配准|重合|拟合',
     'pose|rigid|mesh|rotate|rotation|transform|object model|模型|位姿|旋转|平移|刚体'),
    ('real2sim.fit_light',
     'lighting|light power|lamp|lamps|dimmer|lamp power|盏灯|灯光|灯的功率|光源强度',
     'fit|estimate|recover|match|inverse|solve|反推|拟合|算出|估算|还原',
     'reference frame|footage|photograph|render|frame|实拍|照片|参考图|渲染'),
    ('cad.build',
     'parametric|cad|build123d|occt|参数化|机械制图|零件建模',
     'solid|extrude|extrusion|bore|fillet|holes|step file|bevel|实体|拉伸|孔位|螺栓孔|通孔'),
    # Distinguish the source asset from the requested result. Use multiple
    # independent signals so a file type or an action alone cannot route a job.
    ('mesh.collision', 'mesh|solid|cad|stl|实体|零件|模型', 'collide|collider|collision|碰撞|穿模', 'hulls|physics|convex|仿真|物理|凸包'),
    ('measure.mesh_match', 'solid|mesh|stl|网格|实体|模型', 'reference|target|参考|基准', 'grade|compare|score|评估|比对|打分'),
    ('measure.motion', 'joints|joint|skeleton|骨架|关节', 'foot slide|skating|penetration|skate|jerk|滑步|打滑|穿地|抖动'),
    ('physics.run', 'cpu|processor|处理器', 'simulation|simulate|rigid body|mujoco|仿真|关节模型|刚体', 'step|steps|advance|起点|步进|推演'),
    ('chem.run', 'molecule|molecules|smiles|分子|结构式', 'conformer|conformers|conformation|构象|构型', 'generate|build|low energy|生成|建模|低能'),
    ('blender.preview', 'blend|blender', 'draft|low sample|test render|试渲|草稿|低采样', 'frame|frames|lighting|帧|光照|灯光'),
    ('audio.voice_convert', 'timbre|tone color|voice color|音色|声线', 'change|switch|transfer|replace|convert|alter|different|换|改|变成|转换', 'preserve|preserving|retain|keep|keeping|保留|保持', 'pauses|timing|delivery|cadence|pacing|performance|停顿|语速|节奏|语气|表演'),
    ('audio.voice_convert', 'voice|speaker|timbre|声音|音色|声线', 'swap|transfer|convert|替换|换成|变成|转换',
     'reference|target|voice sample|样音|参考录音|目标音色', 'delivery|timing|performance|pacing|表演|停顿|语速|语气'),
    ('face.from_audio', 'speech|dialogue|recorded|voice|语音|台词|录音', 'jaw|cheek|cheeks|mouth|下颌|脸颊|嘴部', 'curves|rig|blendshapes|曲线|绑定|表情系数'),
    ('audio.voice_consistency', 'characters|character|cast|角色|配音', 'voice|voices|speaker|音色|说话人|声音', 'different|inconsistent|changes|不一致|变了|不同'),
    ('audio.measure', 'mix|recording|audio|录音|混音|音频', 'loudness|louder|quieter|volume|响度|音量', 'measure|reading|levels|测量|读数|测一下'),
    ('sound.measure', 'mix|master|mastering|混音|母带', 'true peak|lufs|真峰值', 'compliance|limit|delivery|pass|验收|超标|达标|交付'),
    ('image.convert', 'image|picture|photo|jpeg|png|照片|图片|图像', 'resize|downsize|downsized|shrink|缩小|缩到|等比缩放|改尺寸'),
    ('image.cutout', 'mask|matte|蒙版|掩码|遮罩', 'feather|soften|羽化|柔化', 'alpha|transparency|transparent|cut out|cutout|透明|抠图'),
    ('image.segment', 'photo|still|picture|image|照片|图片|静帧', 'objects|items|instances|物品|物体|对象|实例',
     'masks|separate masks|each mask|蒙版|掩码|遮罩', 'separate|individual|each|per object|各|每个|逐个|分别'),
    ('image.remove_background', 'prop|product|subject|photo|picture|道具|商品|物品|照片|主体',
     'remove background|transparent cutout|去背|去掉背景|透明底'),
    ('image.geometry', 'image|photo|still|照片|图片|单图', 'normal map|normals|surface|法线|表面', 'pixel|distance|depth|像素|距离|深度'),
    ('video.mocap', 'actor|performer|dancer|dance|舞蹈|舞步|人物|演员', 'skeleton|skeletal|骨架|骨骼', 'rotation|rotations|bvh|joint angles|转动|旋转|关节角'),
    ('media.join', 'clips|segments|片段|视频', 'stream copy|without reencoding|lossless|码流|不重编码|无损', 'join|combine|merge|拼接|接成|合并'),
    ('media.concat', 'clips|segments|片段|短视频', 'concatenate|put together|join|assemble|拼接|拼成|合并'),
    ('media.evidence', 'scene changes|shot changes|cuts|场景切换|切点', 'timestamps|frame times|timing|时间戳|帧时间', 'audio|speech|音频|语音'),
    ('web.snapshot', 'browser|webpage|html|web page|网页|浏览器', 'still|screenshot|snapshot|静止|静态图|静帧|截图|快照'),
    # Require the object and the requested transformation or measurement.
    ('hair.batch', 'hair|strands|tresses|头发|发丝|毛发',
     'stiffness|bending|damping|elasticity|刚度|阻尼|弯曲|弹性',
     'simulate|simulation|sweep|compare|motion|solver|dynamics|parameters|variants|仿真|模拟|扫描|比较|对比|运动|动力学|参数|多组'),
    ('measure.xray', 'scene|reconstruction|room|场景|重建|房间', 'object|objects|物体|物件|物品',
     'discrepancy|disagreement|deviation|mismatch|误差|偏差|不一致|差异', 'frames|views|逐帧|几帧|视角'),
    ('measure.visual', 'render|rendered|rerendered|frames|renders|渲染|成片|画面',
     'compare|against|reference|对比|对照|比对|参考', 'drift|difference|differences|变化|差异|偏移'),
    ('measure.replay', 'run records|render logs|render records|运行记录|渲染记录|调用记录',
     'same settings|same parameters|repeat|rerun|同样设置|相同参数|同一参数|重跑|复现'),
    ('media.transcode', 'video|movie|clip|footage|视频|影片|片源',
     'convert|transcode|reencode|encode|转码|编码成|转成', 'hevc|h 264|h 265|h264|h265|vp9|av1|prores'),
    ('media.concat', 'clip|video|clips|视频|片段', 'trim|cut|extract|剪切|截取|裁剪', 'join|combine|merge|拼接|合并'),
    ('media.probe', 'clip|movie|film|video|media|视频|影片|成片|素材',
     'duration|length|running time|runtime|时长|长度', 'resolution|dimensions|frame size|分辨率|画幅|尺寸'),
    ('media.verify', 'media file|movie file|video file|footage|视频文件|素材文件|片源',
     'check|validate|integrity|decodes|corrupted|readable|检查|校验|损坏|能否解码'),
    ('blender.render', 'blend|blender', 'frame|frames|一帧|单帧|帧图',
     'materials|textures|full quality|final quality|材质|贴图|成片质量'),
    ('video.mocap', 'actor|dancer|performer|舞者|演员|人物',
     'body motion|body movements|full body|全身动作|全身运动|身体动作',
     'clip|video|footage|recording|录像|视频|实拍'),
    ('image.inpaint', 'marked area|painted mask|white mask|涂白|刷白|白色蒙版|涂抹区域',
     'erase|remove|擦掉|抹去|去除|擦除', 'restore|fill|repair|补齐|补全|修复|填补'),
    ('image.depth_layers', 'panel|comic|illustration|painting|flat art|artwork|漫画|分镜|插画|画作|原画',
     'depth layers|layers|planes|parallax|2.5d|分层|图层|景深层|视差', 'split|separate|cut into|拆|拆分|分离|切成'),
    ('audio.speak', 'sentences|lines|paragraph|句子|几句|两句|台词|一段话',
     'narrator|voiceover|spoken|read aloud|朗读|念|读出', 'delivery|spoken take|tone|voice|语气|口气|语调|声线'),
    ('audio.adr', 'line|sentence|phrase|句子|台词|对白',
     'punch in|punch|new reading|retake|replace|补录|重录|替换', 'soundtrack|mix|audio track|混音|音轨|原声'),
    ('measure.layout', 'svg|vector|矢量图', 'label|labels|text|caption|文字|标签',
     'collide|overlap|safe area|safe edge|bounds|重叠|安全区|边界'),
    ('video.face_match', 'actor|actress|performer|cast|演员|选角', 'face|facial|portrait|脸部|人脸|肖像',
     'similarity|compare|compare faces|相似度|比对|比较'),
    # Facial motion, likeness and speech.
    ('video.face_replace',
     'stand in|body double|stunt double|understudy|face donor|donor|供体|替身|替演|代演',
     'face|features|facial|likeness|脸|五官|容貌',
     'put|composite|transfer|swap|replace|paste|替换|换成|合成|合到|贴到|换上|贴回'),
    ('video.face_match',
     'headshot|casting photo|casting still|cast photo|stunt performer|actor|actress|reference face|facial identity|定妆照|证件照|角色照|演员|主角',
     'look like|looks like|resemble|resembling|same person|identity drift|consistency|comparison|比对|像不像|同一个人|同一人|长相|人脸比对|容貌|认得出'),
    ('video.portrait_animate',
     'portrait|headshot|photograph|still image|单张照片|头像|肖像|静态人像',
     'wink|blink|blinks|nod|nods|eyebrow|expressions|expressive|表情|点头|眨眼|抬眉|微笑|摇头',
     'performer|drive|clip|webcam|video|copy|animate|动作|驱动|视频|带动|表演'),
    ('video.lip_sync',
     'lips|lip movement|mouth|lip sync|嘴|口型|嘴型|唇形|唇动|唇部动作',
     'dub|dubbed|dubbing|dialogue|voiceover|synced|new line|配音|录音|新台词|对白|口播'),
    ('audio.speaker_match',
     'recordings|voice sample|voiceprint|speaker identity|speaker|narrator|说话人|试音|样音|声纹|旁白|两段录音|声音样本',
     'same person|same speaker|same voice|different performer|different speaker|不同说话人|similarity|match voices|voice match|声音对比|相似度|比对|同一人|同一个人|同一位|同一把嗓'),
    ('audio.voice_consistency',
     'dialogue|lines|episodes|takes|character|台词|对白|角色|配音|跨镜头',
     'different actor|different voice|sounds different|voice drift|sounding different|consistency|changes voice|声线变|音色变|声线不一|声音变|换了配音|换了演员|音色不同|像换了人|声音不一|声音漂移'),
    ('audio.adr',
     'finished mix|soundtrack|movie|film mix|final cut|成片|原片|电影里|混音',
     'line|dialogue|voiceover|dialog|台词|口误|错词|说错|对白|一句',
     'retake|replace|swap|new take|rerecorded|punch in|新录|补录|重配|重录|替换'),
    ('audio.speak',
     'script|text|story|narration|paragraph|文稿|稿子|文案|文章|旁白稿|解说词',
     'aloud|read out|stock voice|english voice|spoken narration|synthetic voice|朗读|念出|读出|念一遍|合成语音|配成旁白'),
    ('audio.direct',
     'narrator|voiceover|narration|speech|voice actor|旁白|配音|台词|念白|广告词|朗读',
     'emphasis|stress|whisper|intonation|emphasize|emphasise|prosody|word by word|逐词|逐字重音|重读|读重|强调|重音|语调|轻声'),
    ('audio.line_check',
     'script|dialogue|lines|written line|written script|scripted words|scripted line|文案|脚本|台词|台本|对白|原稿',
     'misread|omissions|skip|skipped|skipping|omitted|word error|missing words|漏读|错词|错读|读错|念成|说错|漏念|念错|逐字核对|逐句核对'),
    ('board.from_previs', 'previs|previsualization|预演|预可视化',
     'frames|panels|images|分镜清单|图片|镜头数据', 'storyboard|animatic|分镜板|动态分镜'),
    ('audio.clean',
     'interview|speech|recording|podcast|voiceover|dialogue|采访|录音|人声|对白|播客',
     'buzz|buzzing|hiss|humming|hum|background noise|denoise|底噪|噪声|杂音|电流声|降噪|嗡嗡'),
    ('audio.transcribe',
     'speech|recording|interview|discussion|podcast|旁白|录音|采访|语音',
     'transcribe|transcript|srt|timestamped text|speech to text|subtitles|转写|逐字稿|转成文字|时间标记|生成字幕'),
    # Music and sound.
    ('score.from_cuts',
     'bpm|tempo|tempo map|速度曲线|曲速|节奏',
     'cuts|scene changes|hit frames|edit points|picture edit|卡点|切点|转场|切镜|重拍'),
    ('music.midi',
     'midi|mid|smf|音序|多轨乐谱|音符文件',
     'compose|write|export|compile|merge|save|edit|音符|写成|写一段|编写|编译|导出|编曲',
     'notes|drums|snare|bass line|melody|parts|woodwind|cello|旋律|钢琴|电子鼓|弦乐|大提琴|声部|和弦'),
    ('music.midi',
     'controller lanes|tempo track|conductor track|control change|音序控制器|速度轨|变速轨',
     'compile|merge|export|diagnostic|combine|write|编译|合并|导出|跳变|写成'),
    ('music.render',
     'midi|note file|note files|instrument|instruments|orchestral|synth|音符轨|声部|音序|乐器',
     'stems|stem|separate tracks|audio track|wav|recording|bounce|分轨|声音文件|音频文件|试听|音轨'),
    ('sound.resample',
     'sample|sampler|percussion loop|drum loop|audio clip|采样|鼓循环|音频片段',
     'pitch drop|semitones|octave|varispeed|slice map|onsets|pitch shift|半音|八度|变速|起音|切片|变调'),
    ('sound.patch',
     'pure data|puredata|pd vanilla|pd file|pd|纯数据补丁|调频振荡器',
     'patch|synth|oscillator|fm|offline|process audio|补丁|合成|离线|滤波器'),
    ('sound.design',
     'sound|sound effect|sfx|thunder|whoosh|boom|音效|雷声|呼啸声',
     'procedural|from scratch|without samples|noise synthesis|no recordings|程序化|不使用采样|合成音效|纯合成|噪声生成'),
    ('sound.cues',
     'bar|bars|measure number|小节',
     'beat|beats|拍子|拍点|节拍',
     'picture time|timecode|cue sheet|timeline|时间轴|时间码|时间线|提示表'),
    ('sound.measure', 'beat rate|tempo|bpm|每分钟几拍|节拍速度', 'transients|onsets|beat positions|节拍位置|起音|瞬态'),
    ('audio.measure', 'peak|rms|dbfs|峰值|响度|均方根', 'frequency bands|band energy|spectral energy|低频|高频|频段|频带|频谱能量'),
    ('measure.audio_match',
     'audio|sound cue|cue|sound effects|sounds|音效|声音|配乐',
     'closest|semantic match|similarity|最像|最接近|最符合',
     'brief|description|prompt|描述|提示词|文案'),
    ('foley.events',
     'collision|collisions|collision events|contact events|footsteps|impacts|碰撞事件|碰撞记录|接触点|接触事件|脚步',
     'foley|sounds|sound effect|clacks|thuds|clicks|clinks|响声|撞击声|咔嗒声|拟音|脚步声|音效'),
    ('audio.transcribe',
     'interview|speech|podcast|recording|录音|采访|访谈|语音',
     'each word|word level|individual words|every word|每个字|逐字|每个词|逐词',
     'timestamps|timestamp|timecodes|start and end|timings|时间戳|时间码|起止时间'),
    # Images and moving pictures.
    ('video.frames',
     'video|footage|movie|clip|recording|视频|影片|片段|录像',
     'stills|screenshots|sample frames|extract frames|save frames|frame grabs|抽帧|提取帧|截取画面',
     'every|seconds|interval|timestamps|evenly|jpeg|png|每隔|间隔|等距|时间点|按秒'),
    ('media.probe',
     'streams|video|audio|media file|媒体|音频|视频|码流',
     'codec|codecs|bitrate|chapters|frame rate|编码器|码率|帧率|章节',
     'inspect|read|metadata|list|identify|details|查看|读取|查出|列出|元数据|信息'),
    ('video.pose_track',
     'dancer|pose|performer|人体|舞者|关节',
     'elbow|shoulder|knee|wrist|膝盖|手肘|手腕|肩膀',
     'track|positions|coordinates|keypoints|坐标|位置|轨迹|关键点'),
    ('face.head_fit',
     'face|head|portrait|selfie|脸|头部|人脸|肖像',
     '3d mesh|face mesh|head pose|head tracking|3d head|三维人脸|人脸网格|头部姿态|头部跟踪',
     'fit|reconstruct|track|estimate|build|拟合|重建|跟踪|估计'),
    ('video.camera_solve',
     'camera|lens|相机|摄影机|机位',
     'tracking|camera move|motion|trajectory|运动轨迹|跟踪|移动路径',
     'recover|solve|estimate|calibrate|反推|还原|解算|标定'),
    ('video.segment', 'footage|each frame|every frame|video|视频|每帧|逐帧', 'mask|rotoscope|matte|segmentation|蒙版|遮罩|抠像|分割'),
    ('video.relight', 'footage|video|shot|视频|镜头', 'relight|directional light|fill light|补光|方向光|重新打光'),
    ('video.interpolate', 'fps|frame rate|帧率|帧每秒', 'interpolate|intermediate frames|between|slow motion|插帧|慢动作|补帧'),
    ('image.inpaint',
     'photo|image|texture|photograph|照片|图片|纹理',
     'masked|mask|hole|蒙版|遮罩|选区',
     'restore|repair|erase|fill|remove|去掉|填补|补齐|补全|补起|擦掉'),
    ('image.remove_background', 'background|backdrop|白底|透明底|背景|底色', 'remove|erase|transparent|抠掉|抠出|抠成|透明|去背|去掉背景'),
    ('image.lift_to_splat',
     'depth map|pixel depth|深度图|像素深度',
     'gaussian splats|gaussian splatting|colored point cloud|gaussian points|高斯点|高斯泼溅|彩色点云'),
    ('human.build',
     'human model|human mesh|makehuman|mpfb|人体|人物模型|人形角色',
     'body shape|body proportions|parametric|底模|体型|身体比例|身形|体态'),
    ('web.capture',
     'browser|html|webpage|web page|网页|页面动画',
     'record|capture|video|帧率|录制|录成视频|录成',
     'fps|frame rate|transparent|animation|动效|透明通道|动画'),
    ('svg.render',
     'svg',
     'png|jpeg|jpg',
     'rasterize|rasterise|render to|export at|输出成|导一张|导出为|渲染成|栅格化'),
    ('audio.adr',
     'finished mix|soundtrack|final cut|成片|混音|原片',
     'line|voiceover|narration|dialogue|一句|那句|旁白|台词|对白',
     'replacement take|new take|pickup|rerecorded|补录|重录|重配',
     'replace|swap|align|替换|对齐|换进去|换掉'),
    ('audio.clean',
     'recording|interview|voiceover|dialogue|录音|人声|采访',
     'buzz|hiss|hum|noise|噪音|杂音|底噪',
     'reduce|quiet|denoise|remove|suppress|减轻|消除|去掉|降噪'),
    ('svg.trace',
     'scanned|scan|bitmap|raster|位图|扫描',
     'vector|vectorize|vectorise|vector paths|矢量',
     'svg|editable paths|paths|路径'),
    ('sound.spatial',
     'sound|audio|recording|source|声音|录音|声源',
     'headphones|binaural|ambisonics|耳机|双耳|全景声',
     'left|right|moving|move|motion|pass|passes|around|behind|distance|左右|左边|右边|绕过|身后|移动'),
    ('physics.fit',
     'damping|stiffness|friction|joint inertia|阻尼|刚度|摩擦|惯量',
     'tune|tuning|optimize|optimise|adjust|调参|优化|调整',
     'observed|measured|target motion|motion data|bounds|实测|观测|目标轨迹|参数范围'),
    ('image.pixel_clean',
     'pixel art|pixelated|sprite|像素风|像素画|像素图',
     'grid|uneven cells|palette|limited colors|limited colours|格子|网格|调色板|颜色数量|格点'),
    ('crowd.run',
     'crowd|pedestrians|people|visitors|walkers|人群|行人|游客',
     'walk|walking|steer|steering|move|simulate|行走|移动|模拟',
     'obstacles|avoid|avoiding|around|exits|collisions|goals|避让|绕开|避障|出口|障碍物'),
    ('video.camera_solve',
     'camera|lens|相机|摄影机|机位',
     'poses|positions|pose|position|orientations|path|extrinsics|位置|姿态|朝向|轨迹',
     'recover|estimate|calibrate|solve|infer|反求|反推|标定|估算|解算'),
    ('video.segment',
     'clip|video|footage|视频|短片|录像|影片',
     'isolate|cut out|track|rotoscope|separate|抠出|抠出来|分割|跟踪|抠像',
     'alpha|transparent|mask|cutout|moving object|透明|遮罩|蒙版|运动物体'),
    ('video.grade_match',
     'reference|reference clip|reference image|sample clip|参考图|参考片|参考画面|样片',
     'grade|grading|color|colour|look|色调|色彩|调色',
     'cube|lut|color match|colour match|调色|匹配|色调一致|套用'),
    ('media.concat',
     'clips|clip|videos|footage|片段|素材|视频',
     'seconds|time ranges|in points|subclips|秒|时间段|入点',
     'one mp4|single mp4|one movie|one file|single file|single movie|combined clip|一个文件|一段视频|拼在一起|合成一条'),
    ('video.lip_sync',
     'lip movements|lip movement|mouth|口形|口型|嘴型|嘴形|唇形',
     'recorded dialogue|replacement dialogue|dubbed|new line|配音|重录|新录|补录',
     'align|sync|match|adjust|change|对齐|调整|改一下|同步|修改|改成'),
    ('svg.trace', 'bitmap|raster image|位图|点阵图', 'vectorize|vectorise|trace|tracing|outline|矢量|描成|描摹'),
)
_SIGNALS = tuple((op, tuple(tuple(term if not term.isascii() else " " + term + " " for term in group.split("|"))
                            for group in columns)) for op, *columns in _BRIEFS)
_HAN = re.compile(r"([一-鿿]+)")
_OTHER = re.compile(
    r"\b(?:bank account|(?:checking|savings) account|credit (?:score|rating)|return key|keyboard shortcut|"
    r"library (?:branch|hours|card)|(?:passive|active) voice|grammar|meeting agenda|"
    r"meeting rooms?|conference rooms?|expense reports?|business trips?|reimbursements?|in prose|"
    r"(?:enrolment|enrollment|registration|application) deadlines?|(?:what|which) size (?:fits|should i buy)|"
    r"shampoos?|(?<!air )conditioners?|hair care products?|skin care products?|cosmetics?|"
    r"library fines?|wall outlet|"
    r"watch face|clock face|(?:football|basketball|soccer) (?:game|match)|pitch (?:a |the )?tent|election poll(?:s|"
    r"ing)?|hotel rooms?|book a room|crop rotation)\b")
_ADMIN = re.compile(
    r"\b(?:navigation app|directions app|change my ringtone|buying advice|should i buy|where to buy|respondents|"
    r"planting season|harvest season|fundraiser|fundraising|likeness release|release form|purchase order|"
    r"loan agreement|hotel reservation|booking fee|travel itinerary)\b|酒店|订房|住宿|订票|机票|订餐|订午饭|采购单|开发票|排班|签合同|签署授权|授权费|"
    r"会议议程|\b(?:crop|crops)\b.{0,80}\b(?:harvest|season|rotation)\b|\b(?:random sample|sample size|"
    r"sample of)\b.{0,80}\b(?:rows|spreadsheet|population|survey)\b|\b(?:teacher|instructor|lessons|tutor|"
    r"class)\b.{0,80}\b(?:near me|nearby|in my area)\b")
_PRODUCTION = re.compile(
    r"\b(?:render|animate|illustrate|compose|transcribe|animation|graphic|video|audio|movie|image|photo|photograph|"
    r"recording|footage|clip|soundtrack|scene|mesh|poster|sprite|drawing|texture|svg|blender|midi|synthesize|dubbed|"
    r"music|frames?)\b|拍摄|渲染|对齐|视频|动画|录音|配音轨|照片|画面|合成|音效|换脸|抠图|仿真")


# Explicit rights and language inquiries do not request a media job.
# Do not match an affirmative "with consent" or a request for an operation's docs.
_PHYSICAL_LABEL = re.compile(
    r"\b(?:safety|hazard|warning|compliance) (?:label|sticker)s?\b|安全标贴|警告标签|合规贴纸")
# Literary criticism can mention a media object as part of the phrase under discussion.
_LOST_FILE = re.compile(r"\b(?:recover|restore|retrieve|get back|bring back|undelete)\b.{0,100}\b(?:deleted|erased|lost|trash|recycle bin)\b|\b(?:deleted|lost|erased)\b.{0,80}\b(?:recover|restore|retrieve|get back)\b|(?:找回|恢复).{0,16}(?:删除|丢失|误删)|(?:误删|删除).{0,16}(?:恢复|找回)")
_FILE_NOUN = re.compile(r"\b(?:photos?|videos?|files?|pictures?|images?|recordings?|documents?|clips?|albums?)\b|照片|视频|图片|文件|录音")
_SPEECH_BOUNDARY = re.compile(r"\b(?:voice activity|speech boundaries|speech spans|(?:speech|speaking|talking|dialogue) (?:begins?|starts?|stops?|ends?))\b|语音活动|说话起止|语音边界")
_SPEECH_REVIEW = re.compile(r"\b(?:alternate transcript|second (?:transcript|opinion|pass)|compare voices|voices match|speaker similarity|speaker comparison)\b|第二份转写|复核转写|声纹比对")
_PROSE = re.compile(
    r"\b(?:what (?:does|do|did) .{1,42} mean by|what is meant by|(?:suggest|draft|write|prepare) .{0,35}interview questions?)\b|\b(?:line|slogan|tagline|headline|phrase|wording|copy|dialogue)\b.{0,80}\b(?:sound|feel|seem)s? too \w+|\b(?:why (?:does|do|is)|reviewing (?:a |the )?.{0,24}pitch)\b.{0,115}\b(?:feel|seem|dramatic|frustrating|confusing)\b|这个词.{0,8}什么意思|(?:片名|台词|标题).{0,16}(?:听起来|是否太|是不是太)|"
    r"\b(?:writing|storytelling|screenwriting) (?:advice|tips|suggestions)\b|"
    r"\b(?:written|literary|verbal) portrait\b|\b(?:film|book|movie) review\b.{0,75}\b(?:vague|phrasing|wording|redundant|clich[eé])\b|\b(?:brief|short|plain|simple) definition\b|(?:写作|行文|措辞)(?:建议|技巧|指导)|(?:文字|文章|文稿|小说|散文).{0,36}(?:修改意见|点评|润色|写作建议)|\b(?:critique|feedback|advice|suggestions)\b.{0,60}\b(?:prose|paragraph|essay|writing|written review|written film review|novel|wording)\b")
_MEDIA_OUTPUT = re.compile(
    r"\b(?:render|generate|animate|transcribe|extract|narrate|illustrate|subtitle|export)\b|制作|生成|渲染|导出|转写|\b(?:trim|denoise|dub|cut|caption|crop)\b|\b(?:remove|reduce|clean|suppress)\b.{0,32}\b(?:noise|hiss|hum|buzz|audio|recording)\b|降噪|去噪|剪辑|剪切|配音|加字幕")


def _off_topic(key: str) -> bool:
    if _LOST_FILE.search(key) and _FILE_NOUN.search(key):
        return True
    return bool(_PROSE.search(key) and not _MEDIA_OUTPUT.search(key))


_INQUIRY = re.compile(
    r"^(?:(?:please|can you|could you) )?(?:draft|write|compose) (?:a |an |the )?(?:short |brief )?e-?mail\b|"
    r"^(?:请|帮我|请帮我)?(?:写|起草)(?:一封)?(?:简短的)?邮件|"
    r"\b(?:(?:not |\w+n['’]t )(?:yet )?(?:have|obtain(?:ed)?|received?|secured?|give[ns]?|grant(?:ed)?) "
    r"(?:[\w'’]+ ){0,5}(?:permission|consent)|"
    r"(?:no|without|needs?|lacks?|lacking|withdrew|revoked|withheld) (?:[\w'’]+ ){0,2}(?:permission|consent)|"
    r"(?:permission|consent) (?:was |is |has been )?(?:denied|withdrawn|withheld|revoked)|"
    r"(?:when|what)(?:['’]s| is| are) (?:the )?(?:enroll?ment|registration|application) deadlines?|"
    r"who can authori[sz]e|which licen[cs]e|(?:am i|are we) allowed|can i (?:legally|redistribute)|submission policy|"
    r"proofread|translate the words?|(?:do i|do we) have (?:consent|permission))\b|"
    r"(?:未经|没有|未获|没签|拒绝|撤回).{0,10}(?:同意|授权)|(?:授权|许可)(?:已|被)?(?:撤回|撤销|过期)|法律上|法律许可|只问政策|需要授权|"
    r"发行权|版权归|允许商用|只改语法|翻译成")
_PROVIDER_QUERY = re.compile(
    r"\b(?:(?<!self[ -])hosted|external provider|online model|superdirector)\b|(?<!自)托管|在线模型")
_PROVIDER_TERMS = re.compile(
    r"\b(?:providers?|online models?|generat(?:ion|ors?)|available|availability|pricing|bills?|quota|credits?|gemini|gpt image)\b|"
    r"在线模型|生成模型|供应商|可用|上架|计费|额度|报价")
_MISSING_MASK = re.compile(
    r"\b(?:no|without|missing)(?: a| any)? (?:mask|matte)\b|(?:没有|无|缺少)(?:蒙版|遮罩|掩码)", re.IGNORECASE)
# Treat a request to protect the existing voice as a constraint, never as an
# instruction to transfer it. Do not let the expression cross into a second clause.
_DECLINED_VOICE = re.compile(r"\b(?:don['’ ]?t|do not|never|avoid|skip|not to) (?:make|making|change|changing|convert|converting|transform|transforming)\b.{0,65}\b(?:sound like|sound more like|voice|timbre)\b|(?:不要|别|不想).{0,14}(?:换声|变声|换成|音色)", re.IGNORECASE)
_KEEP_VOICE = re.compile(
    r"\b(?:keep(?:ing)?|retain(?:ing)?|preserv(?:e|ing)|maintain(?:ing)?|protect(?:ing)?|"
    r"(?:without|not|never|don['’]t)\s+(?:chang\w*|alter\w*|replac\w*))"
    r"\s+(?:(?:the|this|my|his|her|their|same|source|current|original|existing|"
    r"(?:speaker|actor|narrator|performer)['’]s)\s+){0,4}"
    r"(?:timbre|voice colou?r|tone colou?r|voice)\b(?!\s+(?:timing|pacing|rhythm|cadence|delivery))|"
    r"\b(?:timbre|voice colou?r|tone colou?r|voice)\s+(?:(?:must|should)\s+)?"
    r"(?:(?:stay|remain)\s+)?(?:unchanged|intact|the same)\b|"
    r"(?:保留|保持|维持|不改|不换|不要改|不要换|不改变|不要改变|别改)(?:原来|原有|当前|录音里|说话人|演员|原本|原始|现有|原声|原|的){0,3}(?:音色|声线)|"
    r"(?:音色|声线)(?:保持|维持)?(?:不要|别|不)(?:变|改|换)", re.IGNORECASE)


def _brief(text: str) -> tuple[str, list[str]] | None:
    """Prefer the most independently supported operation. A tie leaves the lexical results alone."""
    padded = " " + text + " "
    best: dict[str, list[str]] = {}
    for op, columns in _SIGNALS:
        found = []
        for column in columns:
            term = next((t.strip() for t in column if t in padded and t.strip() not in found), None)
            if not term:
                break
            found.append(term)
        else:
            if len(found) > len(best.get(op, ())):
                best[op] = found
    # Attributes of the source or output do not imply a request to inspect or create it.
    if "audio.line_check" in best and re.search(r"check|verify|compare|recorded|missing|核对|检查|漏读|录好|错词", text):
        best.pop("audio.speak", None)
    if "measure.visual" in best and not re.search(r"\b(?:rerender|re render|render again)\b|重渲|重新渲染", text):
        best.pop("blender.render", None)
    if "media.transcode" in best or "media.concat" in best:
        best.pop("media.probe", None)
    if re.search(r"\b(?:transcribe|transcription|denoise|clean up|reduce noise|remove (?:the |background )?(?:noise|hum|hiss|buzz))\b|转写|听写|降噪|去噪", text):
        best.pop("audio.speaker_match", None)
        best.pop("audio.voice_convert", None)
    choices = sorted(best.items(), key=lambda row: -len(row[1]))
    if choices and (len(choices) == 1 or len(choices[0][1]) > len(choices[1][1])):
        return choices[0]
    return None


# Share concepts across the operation catalogue, never across user sessions.
# Each column maps surface forms to ONE semantic vote. An action on its own
# or two synonyms for the same subject cannot select an operation.
_ACTIONS = (
    "adjust edit change modify tweak 编辑 改动 调整 修改", "align alignment register registration 配准 对齐 校准",
    "animate animation animated 驱动 动画 动起来", "build create generate make construct 生成 创建 搭建 制作 建模",
    "clean cleanup denoise denoising 清理 降噪 去噪 消噪", "combine join merge concatenate stitch 拼接 合并 串联",
    "compare match matching comparison similarity 相似 相似度 比较 对比 比对 匹配 对照",
    "convert conversion transcode transcoding 转换 转码 转成 换格式", "detect detection locate find identify 检测 识别 找出 定位",
    "extract export save isolate 提取 导出 抽取 分离", "fit fitting estimate estimation solve recover 拟合 估计 估算 解算 反求",
    "interpolate interpolation 插帧 补帧", "measure analysis analyze analyse measurement 测量 评估 分析",
    "preview thumbnail 预览 缩略图", "reconstruct reconstruction rebuild restore 重建 还原 复原",
    "remove removal delete erase clear 去掉 去除 删除 擦除 移除", "render rendering rasterize rasterise 渲染 出图 栅格化",
    "replace substitute swap replacement swapping 替换 更换 换成 互换", "resample resampling 采样 重采样",
    "segment segmentation mask matte rotoscope 分割 遮罩 蒙版 掩码 抠图 抠出",
    "simulate simulation dynamics 仿真 模拟 动力学", "sync synchronization synchronize synchronise 同步 卡点",
    "synthesize synthesise synthesis synthetic 合成", "track tracking 跟踪 追踪 追随", "train training optimize 训练 优化",
    "transfer copy retarget retargeting 迁移 复制 重定向 转移", "transcribe transcription transcript 转录 转写 听写",
    "upscale upscaling enlarge 放大 超分 超分辨率", "verify validation validate check inspect verification 检查 校验 验证 核对",
)
_OBJECTS = (
    "audio sound recording 音频 声音 录音 音响", "body figure 身体 人体 全身", "camera lens 摄像机 摄影机 相机 机位",
    "clip video footage movie film 视频 影片 片段 成片 素材", "color colour 颜色 色彩 色调", "depth 深度 景深",
    "face facial 人脸 面部 脸部 五官", "frame frames 帧 画面", "geometry geometric 几何", "hair strand 发丝 头发 毛发",
    "image picture photo still photograph 图片 照片 相片 图像 静帧", "light lighting illumination 灯光 光照 光源 照明",
    "mesh 网格 三角网", "motion movement 动作 运动 姿态", "music musical soundtrack 配乐 音乐 乐曲",
    "object subject 物体 物件 对象", "path trajectory 路径 轨迹", "pose 位姿 姿势", "scene 场景 镜头",
    "speech dialogue dialog 语音 台词 对白 口播", "text words 文字 字幕 文本", "voice speaker vocal 声线 嗓音 说话人 音色",
    "web website webpage html browser 页面 网页 浏览器",
)
_VOCAB = {w: group.split()[0] for group in (*_OBJECTS, *_ACTIONS) for w in group.split()}
_VERBS = frozenset(group.split()[0] for group in _ACTIONS)
_DISCARD = _IGNORED | set("any all after against call first file from has have inside out input into keep last "
                          "machine model new old only over output read same take through two up using whether".split())
_LEXEMES = re.compile(r"[a-z0-9]{2,40}|[一-鿿]{1,128}")


def _root(word: str) -> str:
    # Apply the same light inflection handling to documents and requests.
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            root = word[:-len(suffix)]
            if root in _VOCAB or root + "e" in _VOCAB:
                return _VOCAB.get(root, _VOCAB.get(root + "e", word))
    return word[:-1] if len(word) > 4 and word.endswith("s") and not word.endswith(("ss", "is", "us")) else word


def _units(text: str) -> dict[str, str]:
    found = {}
    for token in _LEXEMES.findall(text.casefold()):
        if token.isascii():
            if (token in _VOCAB or token not in _DISCARD) and not token.isdigit():
                found.setdefault(_VOCAB.get(token) or _root(token), token)
            continue
        # Longest non-overlapping Mandarin segments. Unmapped bigrams can
        # still match an exact script fragment in a published alias.
        i = 0
        while i < len(token):
            word = next((token[i:i+n] for n in range(min(6, len(token)-i), 0, -1) if token[i:i+n] in _VOCAB), None)
            if word:
                found.setdefault(_VOCAB[word], word)
                i += len(word)
            else:
                if i + 1 < len(token) and not any(token[i+1:i+1+n] in _VOCAB for n in range(1, 7)):
                    found.setdefault(token[i:i+2], token[i:i+2])
                i += 1
    return found


class _Capabilities:
    """A small inverse index over installed operations. Score names and aliases above descriptions."""

    def __init__(self, nodes: list[dict], taught: dict) -> None:
        self.postings: dict[str, dict[str, float]] = defaultdict(dict)
        for node in nodes:
            op = node.get("name")
            if node.get("type") != "op" or op not in taught:
                continue
            for weight, source in ((0.45, node.get("summary", "")), (1.0, " ".join([op, *node.get("aliases", ())]))):
                for term in _units(source):
                    self.postings[term][op] = weight
        self.idf = {t: math.log1p(len(taught) / len(ops)) for t, ops in self.postings.items()}

    def match(self, text: str) -> tuple[str, list[str]] | None:
        if len(text) > 1024:
            return None
        units = _units(text)
        if _VERBS.isdisjoint(units):
            return None
        scores: dict[str, float] = defaultdict(float)
        matched: dict[str, set[str]] = defaultdict(set)
        for term in units:
            for op, weight in self.postings.get(term, {}).items():
                scores[op] += self.idf[term] * weight
                matched[op].add(term)
        ranking = sorted(scores, key=scores.__getitem__, reverse=True)
        if not ranking or (len(ranking) > 1 and scores[ranking[0]] < scores[ranking[1]] * 1.25):
            return None
        op = ranking[0]
        terms = matched[op]
        # A specific alias subject plus an action, supported by independent tokens.
        actions = terms & _VERBS
        subjects = terms - _VERBS
        distinct = any(self.postings[t][op] == 1 and self.idf[t] >= 1.5 for t in subjects)
        if not actions or not distinct:
            return None
        # Two clues must both be backed by names or aliases. Weak summary
        # matches need at least one further piece of evidence.
        if len(terms) == 2:
            # Long requests need more context. Approximate one word per
            # pair of Han characters, or per English word.
            tokens = re.findall(r"[a-z0-9]{2,40}|[一-鿿]{1,2}", text)
            if len(tokens) > 10 or any(self.postings[t][op] != 1 for t in terms):
                return None
        return op, [word for t, word in units.items() if t in terms][:12]


# Extra multilingual concept index. Every returned row must still be installed
# and have at least one public guide. One page contributes once per concept.
_CROSS_LANGUAGE = (
    "image imagen imagenes foto fotografia 画像 写真 静止画",
    "clip pelicula video secuencia metraje 映像 動画 正片 片子",
    "frame cuadro fotograma fotogramas フレーム 逐帧 每帧",
    "camera camara 视角 カメラ", "depth profundidad distance 远近 深さ 奥行",
    "voice voz voces 音声 声優 说话声音", "narration narracion narrador ナレーション 旁白 解说",
    "speech dialogo conversacion 口播 セリフ 台詞", "line sentence frase 一文 一句",
    "replace cambiar sustituir reemplazar 差し替え 入れ替え 替掉 换掉",
    "text subtitulo subtitulos 文本 原稿", "word palabra 单词 逐字",
    "interview entrevista 访谈 采访 インタビュー", "timestamp tiempo instante 时间戳 時刻",
    "sample muestra 样本 样音 采样 サンプル", "music musica partitura 音楽",
    "note nota notas 音符", "combine combinar unir juntar 一起 合成曲 一括",
    "audio sonido grabado 音源 声音 音效 人声", "noise ruido 雑音 ノイズ 噪声 杂音 噪音",
    "play reproducir tocar 播放 再生", "pause pausa 停顿 間隔", "convert convertir 换成 変換",
    "simulate simulator simulacion simulation シミュレーション", "collision collide 衝突 碰撞",
    "shape forma 形状 外形", "robot robotica ロボット 机器人",
    "estimate estimar 算出 推定", "check confirmar comprobar 確認 検査", "script codigo 脚本 稿子 台本",
    "light lamp lamps 光线 灯具 打光 布光 明かり", "trajectory recorrido 迹线 軌道 轨道 运动路径",
    "color tono tonalidad 色调 カラー", "pixel pixeles 像素 画素 像素画", "surface superficie 表面",
    "direction orientation 朝向 方向", "position ubicacion posicion 位置 座標",
    "reference referencia 标准 参考 参照", "control controller 控制 控制器 制御",
    "material 材料 材质 素材库 素材球 材質", "batch parallel 并行 平行 批量 大量 並列",
    "skeleton skeletal 骨骼 骨架 骨格", "arm brazo 机械臂 手臂 アーム", "joint articulation 关节 関節",
    "step advance 推进 步进 ステップ", "mask silhouette 遮罩 轮廓 マスク",
    "score rating grade rank 评分 打分 评判 採点", "error deviation 偏差 误差 误差值 誤差",
    "benchmark challenge 评测 基准 测评 ベンチマーク 竞赛 比赛 参赛 机器人评测", "animated animacion 动画 アニメーション",
    "remove borrar quitar eliminar 消除 抑制 抑え 移除 除去", "fill rellenar 填充 补上",
    "backdrop background fondo 背景 背后 後ろ", "rotate rotation 旋转 回転",
    "file archivo 文件 ファイル", "format formato 格式 形式", "render dibujar 绘制 描画",
    "join stitch connect 接上 接合 连接 连起来 結合", "output entregar 输出 交付 出力",
    "geometry geometria 几何 形体 幾何", "motion desplazamiento 身体动作 モーション 运动轨迹",
    "recording grabacion captured recorder 录制 实拍 拍摄", "identity likeness 身份 肖像 分身 相貌",
    "consent authorization 授权 许可", "world workcell 世界 虚拟世界", "production produce 制作 制片",
    "real2sim 数字孪生", "task 任务 题目",
    "hidden secret private 隐藏 保密", "verify verifier verificar 校验 验收 验证 审查 查验 検証", "package 包装 打包 导出包",
    "branch fork 分支 变体 分叉", "solution answer 答案 解答", "presenter host 主播 主持人 讲解员",
    "take takes 片次 条次 录音版本", "character 角色 人物", "storyboard 分镜 故事板",
    "encode encoding encoded reencoded 编码 重编码", "time timing 时序 时间",
    "chemistry molecular molecule 化学 分子", "contact 接触 触碰", "energy 能量 能耗",
    "drift 偏移 漂移", "stability 稳定 稳定性", "initial 初始 初态 起始", "policy 策略",
    "crowd pedestrian pedestrians 人群 人流 行人", "avoid 避让 避开 绕开", "particle 粒子 微粒",
    "fluid liquid 水 液体 流体", "robotics 机器人学", "state 状态",
    "tileable seamless tiling 平铺 无缝 重复纹理", "texture 贴图 纹理", "painting 绘景 绘画",
    "resolution 清晰度 分辨率", "art 艺术 美术 画作", "grid 方格 排列",
    "column columns 列数 分列", "thumbnail 缩略图 小样", "screenshot 截屏 截图 快照",
    "puppet puppetry 木偶 纸偶 人偶", "layer layered 分层 图层 层次", "curve 曲线",
    "expression 表情 神态", "mouth lip lips 嘴 嘴唇 口型", "facial 五官 面部", "portrait 肖像照 人像",
    "human humanoid 人形 人体 数字人", "capture 捕捉 捕获", "move moved moving 移动",
    "blend blender", "preview 试看 预览图", "lut 查色表 查找表", "transfer 套用 转移 套到",
    "similarity resemble 相似度 相似", "visual 视觉 画质", "contrast 对比度 反差", "edge 边缘 边界",
    "story 剧本 剧情 故事", "node 节点", "diagram 图表 图示", "dependency 依赖性 依赖 依赖图",
    "vector 矢量 矢量图 向量", "typst typ", "bodymovin lottie", "mermaid mmd",
    "caption subtitle captions 字幕 标题", "clean 干净 整理", "mix mixing mixdown 混音",
    "beats beat 节拍 拍点", "binaural 双耳", "ambisonics 环绕声 全景声", "headphones 耳机",
    "spatial 空间 三维音频", "gain 增益", "pitch 音高 音调", "peak 峰值 峰值电平",
    "microphone mic 话筒 麦克风",
    "track tracks 音轨 声轨", "codec 编码器 编解码器", "fps 帧率", "delivery 成品 交片",
    "duration 长度 时长", "cut cuts 剪辑 剪切 切点", "stream streams 码流 媒体流",
    "face rostro cara 脸部 人脸 顔",
    # Shared concepts for the public pages, worked projects and operation inputs.
    "agent agents assistant assistants 助手 智能体 代理程序", "client 客户端", "several multiple 多个 多名", "team 团队",
    "hosted hosting selfhosting 部署 自托管 自建", "proxy 代理 反向代理", "setting settings 配置 设置",
    "install installation 安装 搭建环境", "engine 引擎", "poster 海报", "release 发布 发行 发版", "newest latest 最新", "note 更新说明 更新日志",
    "version 版本 版号", "change changed changes 更新 变更 改了", "tool 工具", "operation op 操作",
    "read reading 已读 读完", "submit submitting 提交", "catalog inventory 清单 目录", "tutorial 教程", "memory 内存 显存", "cost 费用 成本", "hardware 硬件", "machine 机器",
    "security 安全 安全性", "notice notices 声明", "license licence 许可证 许可协议", "party 第三方",
    "previs previsualization 预演 预可视化", "3d 三维 立体", "route 路线 方案", "body 全身动作",
    "shadow shadows 阴影", "shading 着色", "reflection 反射", "volume 体积", "smooth smoothing 平滑",
    "curve 曲线", "voxel 体素", "quaternion 四元数", "vectorize vectorise 矢量化", "raster bitmap 位图",
    "layout 版面 排版 布局", "overlap 重叠", "font 字体", "stroke 描边", "typography 字排 字体设计",
    "layer 图层", "compositing compositor composites composite 合成画面 图层合成", "fog haze mist 雾气 雾效 薄雾", "cache caching 缓存",
    "physics 物理", "cloth 布料 布料模拟", "rig 绑定 骨架绑定", "rigid 刚体", "constraint 约束",
    "shot shots 镜头设计", "card cards 镜头卡 分镜卡", "lens 焦距 焦段", "palette 调色板 色板",
    "turntable 转台 旋转展示", "model 模型", "modeling modelling 造型", "transparent 透明 透明度",
    "shader 着色器", "fragment 片元", "alpha 透明通道", "feather 羽化", "label labels 标签",
    "sheet 拼图 缩略图集", "print printing 打印", "duration 耗时 用时", "gpu 显卡 图形卡", "width 宽度", "height 高度", "interval evenly 间隔 定时",
    "sampling 抽帧 抽取帧", "probe 探测", "metadata 元数据", "channel 声道 通道", "loudness 响度",
    "bitrate 码率 比特率", "container 封装 容器", "tolerance 容差", "quality 质量", "silence 静音",
    "aspect 宽高比", "resolution 尺寸", "scale 缩放", "notation 乐谱", "tempo 曲速 节奏速度",
    "script screenplay 剧本文件", "replay 回放 重播", "trajectory 行进路线",
    "synthesizer synthesiser synth 合成器", "orchestra orchestral 管弦乐", "landmark landmarks 关键点",
    "timeline 时间线 时间轴", "transcript 逐字稿", "timing 定时信息", "chapter 章节", "hull 凸包",
    "rollout rollouts 仿真序列", "gripper 夹爪", "actuator 执行器", "damping 阻尼", "friction 摩擦 摩擦力",
    "cue 提示点", "instrument 乐器", "loop 循环", "oscillator 振荡器", "stem stems 分轨",
)
# Story vocabulary belongs to worked examples. Keep it out of operation routing.
_STORIES = (
    "curtain curtains 帘幕 窗帘 丝帘", "candle candlelight 烛光 烛火",
    "clip 录像", "train 列车 火车 地铁 末班车", "rat rats 老鼠", "station 车站 站台", "porter 搬运工",
    "tide tides tidal 潮汐 潮水", "boat 小船 划艇", "rain 雨水 雨滴 下雨", "duck 鸭子 橡皮鸭",
    "splash 水花 飞溅", "cat cats 猫 小猫", "snow 雪地 雪景", "summer 夏天 夏季", "weathercock weathervane 风向标", "wind 阵风 风力 大风", "storm 暴风雨 风暴",
    "jar 玻璃罐 玻璃瓶 罐子", "mouse 小鼠 小老鼠", "garden 花园", "courtyard 庭院 院子", "portal 传送门",
    "market 集市 市场", "balloon 气球", "iris 光圈", "moth 飞蛾", "silk 丝绸", "candle 蜡烛",
    "hovercraft 气垫船", "race racing 竞速 赛跑 比赛", "chain 连锁", "reaction 反应", "dominoes domino 多米诺骨牌 骨牌",
    "dandelion 蒲公英", "seed 种子", "swarm 集群", "helper 辅助函数", "scheduler 调度器",
)
_CROSS = {word: _VOCAB.get(row.split()[0], row.split()[0])
          for row in _CROSS_LANGUAGE for word in row.split()}
# Navigation cues carry different meanings on a reference page than in a production brief.
_PAGE_WORDS = {**_CROSS, **{w: row.split()[0] for row in (
    "agent assistant agents assistants 助理 协作者", "shared sharing 共享 共用",
    "overview introduction newcomer orientation 概览 入门 简介",
    "contribution contributing contributor contribute patch 贡献 补丁 修复",
    "install installed installing setup 安装 装好 本地安装", "download downloaded 下载",
    "catalog collection catalogue inventory 汇总 目录 总览", "worked walkthrough sample 示范工程 范例工程",
    "code coded program 代码 程序", "screening screenings 展映 放映",
    "conflict conflicts overlapping collision 冲突 版本冲突", "coordinate parallel simultaneous 同时 并行 协调 协作",
    "change changed changes update updates 改动 更新 变更", "note notes changelog 更新日志 更新记录",
    "align lining aligned alignment 对齐", "line lines row rows 行 双行",
) for w in row.split()}}
_STORY_WORDS = {**_CROSS, **{w: row.split()[0] for row in _STORIES for w in row.split()}}
# Pool technical synonyms within a secondary operation index. A word alone
# supplies neither an operation nor a teacher.
_DOMAIN = {**_CROSS, **{w: _VOCAB.get(group.split()[0], group.split()[0])
                        for group in (
    "image photos stills 静态图 静照 大图 原图",
    "grid arrange arranging arranged 拼版 排成 排在",
    "order ordered 顺序", "row rows 行数",
    "normal normals 法线 法向 法向量", "depth distance 距离", "metre metres meters meter 米数 米",
    "raster scanned scan 扫描 扫描件 栅格图",
    "text wording 字样 字迹 小字", "overlap overlaps overlapping 重叠 叠压 压住",
    "bounds bounding boundary border 边框 范围",
    "animate 动效", "grade grading 调色", "color palette",
    "interpolate inbetween", "between intermediate 之间 中间",
    "slow 慢速 慢放 慢镜头", "play played playback 播放",
    "clip excerpt excerpts shots shot 选段", "character protagonist 角色 主角 配角",
    "speech lines 剧中对白",
    "verify inspect 检验 复核 核实", "measure measurements 指标 测算",
    "parameter parameters 参数", "estimate estimated 估算 估计", "result results 结果",
    "surface surfaces 表面 曲面", "trajectory trajectories 轨迹", "match matched matching 吻合 匹配",
    "solid 实体", "keyframe keyframes 关键帧",
    "simulate simulated simulation 模拟 仿真", "sound sounds 声音", "audio recording recordings 录音",
    "render rendered renderings 渲染", "draw drawing 绘图", "report reports 报告",
    "switch switched switching changes 换了", "decode decodes decoder 解码",
    "print printed 打印", "source sources 源文件", "log logs 日志",
) for w in group.split()}}
_LATIN = re.compile(r"[a-z0-9]{2,40}|[一-鿿ぁ-ヿ]{1,128}")
_NEUTRAL = frozenset(("does could our now here where already these those right please want like file "
                      "using need needs about show through all without at for our their across each very re no other before after "
                      "also ask asks tell send que por los las una del para con sin entre como esta este 一下 帮我 我想 需要").split())
_ADMIN_TASK = re.compile(
    r"\b(?:billing|payment|refund|purchase|purchasing|registration fee|renewal|subscription|invoice|"
    r"(?:book|buy|reserve) (?:a |the )?(?:train|bus|plane) tickets?|(?:how|where) (?:do|can) i buy|"
    r"credit card|charged twice|(?:work from home|office|company) policy|email signature|"
    r"appointments?|reschedule|meeting|permissions? to (?:access|view|see|open)|postage|rental|admission|conference|room keys?|spare keys?|lost keys?|fee|post[ -]?code|customer support|warranty)\b|"
    r"值班|档期|课程安排|改课|请假|邮件|排期|财务|租金|预算|续费|转授权|保修|报修|报名|授权书|通告|采购|签约|订阅|预约|予約|請求書")
_MEDIA_TASK = re.compile(
    r"\b(?:animate|generate|render|editing|synthesi[sz]e|simulate|transcribe|compose|record|"
    r"mask|replace|compare|extract|align|measure|convert|visuali[sz]e)\b|制作|动画|生成|渲染|提取|"
    r"替换|转写|合成|录制|换脸|克隆|对齐|测量|绘制|转成|(?:修改|调整|改一下|同步).{0,16}(?:嘴型|口型|唇形|嘴形)")


_HELP = re.compile(r"\b(?:workflow|guide|instructions|tutorial|steps|checklist|manual)\b|流程|指南|教程|步骤|说明|清单")
_EXAMPLE = re.compile(r"\b(?:examples?|demo|worked project|sample project)\b|示例|范例|样例|案例|例子|演示项目|示范片|哪部|哪一部")
# A task benchmark can itself be the deliverable. Prefer a reference only for an explicit lookup.
_DOCUMENT = re.compile(r"\b(?:docs?|documentation|manual|readme|release notes|methods?|cookbook|technical notes?|project overview|community rules|contributing|pull requests?|required reading|(?:cpu|gpu|hardware|performance) benchmarks?|benchmark results|inventory|catalogue|comparison table)\b|文档|手册|版本更新|更新说明|技术指南|资料|笔记|对照表|分类表|片单|汇总表|贡献指南|协作指南|示范工程|复盘|版本冲突")
_ACCENTS = str.maketrans("áéíóúüñ", "aeiouun")


def _concepts(text: str, words: dict[str, str] = _CROSS) -> dict[str, str]:
    source = unicodedata.normalize("NFKC", text.casefold())
    normalized = source.translate(_ACCENTS)
    result = {}
    for m in _LATIN.finditer(normalized):
        token = m[0]
        if token.isascii():
            if token.isdigit() or token in _NEUTRAL:
                continue
            if token in _DISCARD and token not in _VOCAB:
                continue
            stem = _VOCAB.get(token) or _root(token)
            concept = words.get(token) or words.get(stem) or stem
            if concept not in _NEUTRAL:
                result.setdefault(concept, source[m.start():m.end()])
            continue
        start = 0
        while start < len(token):
            word = next((token[start:start+n] for n in range(min(10, len(token)-start), 0, -1)
                         if token[start:start+n] in words or token[start:start+n] in _VOCAB), None)
            if word:
                result.setdefault(words.get(word) or _VOCAB[word], word)
                start += len(word)
            else:
                if start + 1 < len(token) and not any(token[start+1:start+1+n] in _VOCAB or
                                                      token[start+1:start+1+n] in words for n in range(1, 11)):
                    raw = token[start:start+2]
                    if raw not in _NEUTRAL:
                        result.setdefault(raw, raw)
                start += 1
    return result


class _Profiles:
    """Combine operation aliases, runtime descriptions and multilingual cue groups."""

    def __init__(self, nodes: list[dict], taught: dict, category: str = "op", *,
                 inputs: Mapping[str, list[str]] | None = None, fallback: bool = False) -> None:
        self.post = defaultdict(dict)
        self.weights = {}
        self.words = {"doc": _PAGE_WORDS, "example": _STORY_WORDS}.get(category, _CROSS)
        self.fallback = fallback
        if fallback:
            self.words = _DOMAIN
        self.page = category in ("doc", "example")

        def add(op: str, text: str, weight: float) -> None:
            for term in _concepts(text, self.words):
                self.post[term][op] = max(weight, self.post[term].get(op, 0))

        for node in nodes:
            op = node.get("name")
            if node.get("type") != category or op not in taught:
                continue
            add(op, " ".join([op, *node.get("aliases", ())]), 1.3)
            if category == "doc":
                add(op, node.get("purpose", ""), 1.7)
            add(op, node.get("summary", ""), 1)
            if not fallback:
                add(op, node.get("guidance", "")[:720], .6)
            if inputs:
                add(op, " ".join(inputs.get(op, ())), .75)
        # A short fallback must be corroborated by the indexed operation,
        # independent of curated search cues and extra guidance.
        self.catalogue = {t: frozenset(ms) for t, ms in self.post.items()} if fallback else {}
        for op, *groups in _BRIEFS:
            if op in taught:
                add(op, "|".join(groups), 1)
        if self.page:
            # Asking for an example or guide is not itself subject evidence.
            for hint in ("doc", "example", "guide", "md", "tutorial", "method", "project", "文档", "手册", "资料"):
                self.post.pop(hint, None)
        for term, matches in self.post.items():
            self.weights[term] = math.log1p(len(taught) / len(matches))

    def match(self, query: str) -> tuple[str, list[str]] | None:
        if not 2 <= len(query) <= 768:
            return None
        terms = _concepts(query, self.words)
        aligned = defaultdict(dict)
        # Overlapping, untranslated Chinese bigrams can bridge grammatical words.
        # Prefer recognized concepts when the request has enough of them.
        mapped = self.words is _PAGE_WORDS and sum(t.isascii() and t in self.post for t in terms) >= 3
        for term in terms:
            if self.fallback and (not term.isascii() or term in {"consent", "approved", "permission", "cleared"}):
                continue
            for op, quality in self.post.get(term, {}).items():
                aligned[op][term] = self.weights[term] * quality * (.8 if mapped and not term.isascii() else 1)
        # Limit correlated evidence and reduce the impact of long briefs.
        ranked = sorted(((sum(sorted(e.values(), reverse=True)[:6]), op) for op, e in aligned.items()),
                        reverse=True)
        if not ranked:
            return None
        score, op = ranked[0]
        clues = aligned[op]
        # The score floor rises for diffuse queries, and a close rival vetoes.
        runner = ranked[1][0] if len(ranked) > 1 else 0
        count = sum(t in self.post for t in terms) if self.fallback else len(terms)
        if (score < 4 + min(count, 24) * .08 or score < 1.15 * runner or len(clues) < 2
                or not any(self.weights[t] >= 2 and self.post[t][op] >= .9 for t in clues)):
            return None
        # Long briefs need title or alias support for both clues. Page summaries
        # are also curated, unlike the opening paragraph of an arbitrary file.
        minimum = 1 if self.page else 1.3
        if self.fallback:
            if len(clues) < 3 and (
                    score < 5.5 or score < 2 * runner
                    or any(self.weights[t] < 2 or op not in self.catalogue.get(t, ()) for t in clues)):
                return None
            minimum = 1
        if len(clues) == 2 and len(terms) > 6 and any(self.post[t][op] < minimum for t in clues):
            return None
        return op, [word for t, word in terms.items() if t in clues][:12]


def _verification_only(kind, hits, key) -> bool:
    """A likeness check alone does not need an identity edit or new motion."""
    return bool(kind in (None, "node") and hits and hits[0].get("node") == "op:video.face_match"
                and not re.search(r"\b(?:replace\w*|swap\w*|paste|composite|transfer|animate\w*|motion|donor)\b|"
                                  r"替换|供体|替身|换脸|合成|动作|驱动|动画", key))


def _without_face_edits(rows):
    return [r for r in rows if r.get("node") not in ("op:video.face_replace", "op:video.portrait_animate")]


class Search:
    """One inverted index per installed corpus. Markdown companions count for their own guide. Graph pages are
    indexed from the same structured records as their text, avoiding thousands of file opens on a cold query."""

    def __init__(self, guides: Guides) -> None:
        self.rows = {row["path"]: row for row in (*guides.rows, *guides.node_rows)}
        self.postings: dict[str, dict[str, int]] = defaultdict(dict)
        self.parent: dict[str, str] = {}
        self.links: dict[str, list[tuple[str, str]]] = defaultdict(list)
        self.skills = {s["name"]: s["path"] for s in guides.index["skills"]}
        self.exact: dict[str, set[str]] = defaultdict(set)
        self.aliases: dict[str, set[str]] = defaultdict(set)
        self.phrases: set[str] = set()
        self.taught: dict[str, set[str]] = defaultdict(set)
        self.companions: dict[str, str] = {}
        self.filenames: dict[str, list[str]] = defaultdict(list)
        for parent, files in guides.beside.items():
            if self.rows[parent]["kind"] != "skill":
                continue
            for file in files:
                if file.endswith(".py"):
                    self.companions[file] = parent
                    self.filenames[PurePosixPath(file).name.casefold()].append(file)
                    self.filenames[file.casefold()].append(file)
        for entry in guides.index["start_here"]:
            path = entry["path"]
            self.rows.setdefault(path, {"kind": "doc", "path": path, "title": path,
                                        "description": entry.get("why", "")})
        for path, row in self.rows.items():
            self.add(path, row["title"], 5)
            self.add(path, row["description"], 3)
            self.add(path, path, 2)
            self.exact[row["title"].casefold()].add(path)
            for file in (() if row["kind"] == "node" else (path,)) + tuple(guides.beside.get(path, ())):
                if not file.lower().endswith((".md", ".markdown")):
                    continue
                try:
                    body = guides.read(file).decode("utf-8")
                except (RenderRefusal, UnicodeDecodeError):
                    continue  # missing companion in a partial checkout, never read outside the map
                self.parent[file] = path
                self.add(file, body, 1)
                self.add(file, " ".join(line for line in body.splitlines() if line.startswith("#")), 3)
        pages = {row["node"]: row["path"] for row in guides.node_rows}
        for node in guides.graph["nodes"]:
            path = pages.get(node["id"])
            if path and node.get("locator") in guides.styles:
                try:  # a style is searched by its own file's words as well as its entry's
                    self.add(path, guides.read(node["locator"]).decode("utf-8"), 1)
                except (RenderRefusal, UnicodeDecodeError):
                    pass
            if path:
                # Limitations often mention unrelated tools. Use only the
                # title as a low-weight cue and never as an operation alias.
                for source in node.get("readings", ()):
                    self.add(path, source["name"], 2)
                for alias in node.get("aliases", ()):
                    self.add(path, alias, 5)
                    self.exact[alias.casefold()].add(path)
                    if len(alias) >= 2 and any("一" <= c <= "鿿" for c in alias):
                        self.phrases.add(alias.casefold())
                    if alias and node.get("type") == "op":
                        self.aliases[_alias_key(alias)].add(path)
                self.add(path, " ".join(v for v in node.values() if isinstance(v, str)), 2)
        for edge in guides.graph["edges"]:
            src, dst = pages.get(edge["from"]), pages.get(edge["to"])
            if src and dst:
                relation = edge["type"]
                self.links[src].append((relation, dst))
                self.links[dst].append(("inverse:" + relation, src))
        for op in guides.index.get("ops", ()):
            for name in op.get("skills", ()):
                if name in self.skills:
                    self.add(self.skills[name], op["name"], 3)
                    self.exact[op["name"].casefold()].add(self.skills[name])
                    self.taught[op["name"].casefold()].add(self.skills[name])
        # Attach each skill's own taught ops in priority order (family-matched and narrower ops before
        # cross-cutting alphabetical ops) before bridging remaining graph node links, so near and
        # card.next on a skill lead with its primary operations.
        by_skill: dict[str, list[str]] = defaultdict(list)
        for op_name, skill_paths in self.taught.items():
            for skill_path in skill_paths:
                by_skill[skill_path].append(op_name)
        for name, skill_path in self.skills.items():
            slug = re.sub(r"^render-(?:box|studio|pipeline)-", "", name)
            slug_tokens = {t for t in re.split(r"[-_]", slug) if t}
            ordered = sorted(
                by_skill.get(skill_path, ()),
                key=lambda op: (0 if op.split(".", 1)[0] in slug_tokens else 1, len(self.taught[op]), op),
            )
            existing = set(self.links[skill_path])
            for op_name in ordered:
                op_page = pages.get("op:" + op_name)
                if op_page and ("uses", op_page) not in existing:
                    self.links[skill_path].append(("uses", op_page))
                    existing.add(("uses", op_page))
        # Bridge curated guide paths (SKILL.md, docs/styles/*.md, etc.) to their graph node's typed links
        # so near and card.next on a guide path return real typed neighbours instead of [].
        locators: dict[str, str] = {}
        for node in guides.graph["nodes"]:
            node_path = pages.get(node["id"])
            loc = node.get("locator")
            if node_path and loc and loc in self.rows and loc != node_path:
                locators[node_path] = loc
        for name, skill_path in self.skills.items():
            node_path = pages.get("skill:" + name)
            if node_path and skill_path in self.rows:
                locators.setdefault(node_path, skill_path)
        for node_path, guide_path in locators.items():
            existing = set(self.links[guide_path])
            for relation, dst in self.links.get(node_path, ()):
                mapped_dst = locators.get(dst, dst)
                if mapped_dst != guide_path and (relation, mapped_dst) not in existing:
                    self.links[guide_path].append((relation, mapped_dst))
                    existing.add((relation, mapped_dst))

        self.capabilities = _Capabilities(guides.graph["nodes"], self.taught)
        params = {op["name"]: op.get("params") or () for op in guides.index.get("ops", ())}
        self.profiles = _Profiles(guides.graph["nodes"], self.taught, inputs=params)
        self.fallback = _Profiles(guides.graph["nodes"], self.taught, inputs=params, fallback=True)
        # Docs and examples are separate from graph nodes. Use only the indexed
        # fields and the opening of an already-read Markdown page, once per guide.
        self.references = {}
        for kind in ("doc", "example"):
            pages = []
            for entry in guides.index.get(kind + "s", ()):
                path = entry["path"]
                if path not in self.parent:  # no readable Markdown page in a partial install
                    continue
                intro = guides.files[path][:2048].decode("utf-8", errors="ignore")
                pages.append({"type": kind, "name": path, "aliases": [self.rows[path]["title"],
                              *(entry.get("sections") or ()), entry.get("teaches") or "",
                              *(entry.get("search_phrases") or {}).values()],
                              "purpose": " ".join((entry.get("search_phrases") or {}).values()),
                              "summary": self.rows[path]["description"], "guidance": intro})
            self.references[kind] = _Profiles(pages, {page["name"]: True for page in pages}, kind)
        self.lessons = _Profiles(guides.graph["nodes"], self.skills, "skill")

    def breadth(self, path: str) -> tuple[int, str]:
        """Prefer the more specialized teacher if lexical evidence cannot decide."""
        return sum(path in teachers for teachers in self.taught.values()), path

    def add(self, path: str, text: str, weight: int) -> None:
        for term in _terms(text):
            posting = self.postings[term]
            posting[path] = max(weight, posting.get(path, 0))

    def find(self, kind: str | None, query: str, primary=()) -> tuple[list[dict], list[str]]:
        """Resolve companion names and purpose before presenting the skill shortlist."""
        key = query.strip().casefold()
        exact = key in self.exact or key in self.filenames or _alias_key(key) in self.aliases
        if kind in (None, "node", "skill") and not exact:
            if not kind and _off_topic(key):
                return [], []
            if _INQUIRY.search(key) or (_PHYSICAL_LABEL.search(key) and not _PRODUCTION.search(key)):
                return [], []
            # A provider or input prerequisite belongs to a lesson, not a local job.
            lesson = None
            if _PROVIDER_QUERY.search(key) and _PROVIDER_TERMS.search(key):
                lesson = "render-box-generators"
            # A missing mask cannot serve as an input for a cutout or inpainting.
            cleaned = _MISSING_MASK.sub(" ", query)
            if cleaned != query and not re.search(r"\b(?:mask|matte)\b|蒙版|掩码|遮罩", cleaned, re.I):
                if _brief(_alias_key(_HAN.sub(r" \1 ", cleaned.casefold()))):
                    query, primary = cleaned, ()
                elif not lesson and re.search(r"\b(?:erase|fill|inpaint|feather)\b|擦掉|填补|补全|羽化", key):
                    lesson = "render-box-cutout-inpaint"
            if lesson:
                path = self.skills.get(lesson)
                if not path or kind == "node":
                    return [], []
                return [{**shown(self.rows[path]), "via": [], "matched": []}], [path]
        if kind in (None, "node", "skill") and not exact and (_KEEP_VOICE.search(query) or _DECLINED_VOICE.search(query)):
            # Rank the requested edit without scoring the protected attribute.
            hits, skills = self._resolve(kind, _KEEP_VOICE.sub(" ", _DECLINED_VOICE.sub(" ", query)).strip(), ())
            teacher = self.companions.get("skills/render-box-identity/voice_clone.py")
            if hits and hits[0].get("type") == "op" and hits[0]["title"] != "audio.voice_convert":
                if teacher in self.taught.get(hits[0]["title"], ()):
                    teacher = None  # Another operation may have the same teacher.
            hits = [row for row in hits if row.get("node") not in ("op:audio.voice_convert", "tool:openvoice-lite")
                    and row["path"] != teacher and not (teacher and row.get("node") == "skill:render-box-identity")]
            return hits, [p for p in skills if p != teacher]
        hits, skills = self._resolve(kind, query, primary)
        # Speech-boundary analysis plus transcript review spans several tools.
        # Lead with the installed workflow while keeping individual operations discoverable.
        if kind in (None, "skill") and not exact and _SPEECH_BOUNDARY.search(key) and _SPEECH_REVIEW.search(key):
            teacher = self.skills.get("render-box-speech-recognition-detail")
            if teacher:
                lesson = {**shown(self.rows[teacher]), "matched": [], "via": []}
                hits = [lesson, *(h for h in hits if h["path"] != teacher)][:CANDIDATES]
                skills = list(dict.fromkeys([teacher, *skills]))[:5]
        if not exact and _verification_only(kind, hits, key):
            hits = _without_face_edits(hits)
        return hits, skills

    def with_context(self, key: str, hits: list[dict], skills: list[str]) -> tuple[list[dict], list[str]]:
        """Keep the method apart from the project and style readings. None grants a receipt."""
        if (key in self.exact or key in self.filenames or _alias_key(key) in self.aliases
                or _INQUIRY.search(key) or _off_topic(key) or _CONTEXT_ONLY.search(key)):
            return hits, skills
        world = self.skills.get("render-box-worlds")
        cue = _ongoing(key)
        skip = _SKIP_SAVE.search(key)
        mentioned = re.search(r"\b(?:worlds?(?! rules)|versions?|checkpoint|branch|fork)\b|世界|分支", key)
        if world and (skip or (not cue and not mentioned)):
            hits = [h for h in hits if h["path"] != world]
            skills = [s for s in skills if s != world]
        if world and cue and not skip:
            hits = [{**shown(self.rows[world]), "via": [], "matched": [cue[0]]},
                    *(h for h in hits if h["path"] != world)]
            skills = [world, *(s for s in skills if s != world)]
        if (re.search(r"\b(?:blender|blend)\b", key)
                and re.search(r"\b(?:relight|change (?:the )?lighting|adjust (?:the )?lights?)\b|重新布光|重新打光", key)
                and not re.search(r"\b(?:estimate|fit|infer|recover|measurement|match|solve)\b|估算|反推", key)):
            # Directing light on a scene differs from fitting a real light to measurements.
            for name in ("render-studio-lighting", "render-box-blender"):
                teacher = self.skills.get(name)
                if teacher:
                    pos = int(bool(skills and skills[0] == world))
                    hits = [h for h in hits if h["path"] != teacher]
                    hits.insert(pos, {**shown(self.rows[teacher]), "via": [], "matched": ["blender"]})
                    skills = [p for p in skills if p != teacher]
                    skills.insert(pos, teacher)
        # Exact lookups stay exact. In a mixed request keep the first method in view.
        at = int(bool(skills and world == skills[0]))
        for name, pattern in _STYLE:
            style = self.skills.get(name)
            if style and (match := pattern.search(key)):
                if any(h.get("type") == "op" for h in hits[:at + 1]):
                    at += 1
                hits = [h for h in hits if h["path"] != style]
                hits.insert(at, {**shown(self.rows[style]), "via": [], "matched": [match[0]]})
                skills = [s for s in skills if s != style]
                skills.insert(at, style)
                break
        else:
            # Every ongoing project needs a target even when the brief names
            # no particular style. Do not displace a specific method.
            planning = self.skills.get("render-box-planning")
            if at and planning and planning not in skills[:4]:
                hits = [h for h in hits if h["path"] != planning]
                hits.insert(2, {**shown(self.rows[planning]), "via": [world], "matched": []})
                skills.insert(2, planning)
            if at and (direction := self.skills.get(_direction(key))) and direction not in skills[:4]:
                hits = [h for h in hits if h["path"] != direction]
                hits.insert(3, {**shown(self.rows[direction]), "via": [world], "matched": []})
                skills.insert(3, direction)
        # A task can imply a project while asking primarily for a creative
        # technique. Keep its best method first in matches, and the world first
        # in the independent list of required reading.
        if (len(hits) > 1 and hits[0]["path"] == world and hits[1].get("matched") and cue and not mentioned
                and not _SAVE_PROJECT.search(key) and not _CONTINUING.search(key)
                and not re.search(r"\b(?:project|editable|handoff|resume)\b|工程|存档|交接", key)):
            hits[0], hits[1] = hits[1], hits[0]
        return hits[:CANDIDATES], list(dict.fromkeys(skills))[:5]

    def _resolve(self, kind: str | None, query: str, primary) -> tuple[list[dict], list[str]]:
        hits, skills = self._rank(kind, query, primary)
        reference = None
        key = query.strip().casefold()
        # A Chinese sentence often has no whitespace. Recover the longest
        # indexed expression without splitting every character into a term.
        if not hits and key not in self.exact and not key.isascii():
            phrase = max((s for s in self.phrases if s in key), default="", key=lambda s: (len(s), s))
            if phrase:
                hits, skills = self._rank(kind, phrase, ())
        if key not in self.exact and key not in self.filenames and _alias_key(key) not in self.aliases:
            resource = kind
            # A hardware cost comparison may mention a budget. Require an explicit
            # documentation request and technical subject before relaxing the admin filter.
            technical = _DOCUMENT.search(key) and re.search(r"\b(?:cpu|gpu|benchmark)\b|显卡|算力|硬件", key)
            if not resource and not (_OTHER.search(key) or _ADMIN.search(key)
                                     or (_ADMIN_TASK.search(key) and not technical)):
                if _EXAMPLE.search(key):
                    resource = "example"
                elif _DOCUMENT.search(key) or (_HELP.search(key) and not hits):
                    resource = "doc"
                elif not hits and not skills:
                    if re.search(r"\b(?:film|short|movie)\b|短片|电影|影片", key):
                        resource = "example"
                    elif re.search(r"\b(?:agent|agents|assistant|assistants|install|deployment|hosting|tls|licensing)\b|智能体|助手|助理|安装|装好|部署|自托管|发版", key):
                        resource = "doc"
            choice = None
            if resource in self.references:
                choice = self.references[resource].match(key)
            elif not kind and not hits and not skills and not (
                    _OTHER.search(key) or _ADMIN.search(key) or _ADMIN_TASK.search(key)):
                # Only fall back on a single unambiguous reference when no direct route matched.
                choices = [v for ref in self.references.values() if (v := ref.match(key))]
                if len(choices) == 1 and len(choices[0][1]) >= 3:
                    choice = choices[0]
            if choice:
                path, evidence = choice
                page = {**shown(self.rows[path]), "matched": evidence, "via": []}
                if kind in self.references or _DOCUMENT.search(key) or _EXAMPLE.search(key):
                    return [page, *[h for h in hits if h["path"] != path]][:CANDIDATES], skills
                # An implicit page match must not hide an applicable operation or its skill.
                reference = page
        words = set(_WORDS.findall(key))
        routing = []
        for script, columns in _TOPICS.items():
            file = "skills/render-box-" + script
            if file not in self.companions:
                continue
            matched = _topic_matches(key, words, columns)
            if matched:
                routing.append((file, matched))
        # Preserve exact aliases, indexed titles, attachments, and the literal guides/candidates lists.
        intent = None
        if kind in (None, "skill", "node") and key not in self.exact and key not in self.filenames:
            text = _alias_key(_HAN.sub(r" \1 ", unicodedata.normalize("NFKC", key)))
            if text not in self.aliases:
                if not kind and (_OTHER.search(text) or _ADMIN.search(text)) and not _PRODUCTION.search(text):
                    return [], []
                intent = _brief(text)
                # Avoid displacing existing choices, including lessons. Only a
                # previously empty shortlist needs the operation index.
                if not intent and not skills and not routing:
                    intent = self.capabilities.match(text)
                if not kind and _ADMIN_TASK.search(text) and not _MEDIA_TASK.search(text):
                    return [], []
                if not intent and not routing and not (hits and hits[0].get("type") == "op"):
                    if (kind == "skill" or _HELP.search(key)) and kind != "node" and not skills:
                        advice = self.lessons.match(key)
                        if advice:
                            name, evidence = advice
                            path = self.skills[name]
                            row = {**shown(self.rows[path]), "matched": evidence, "via": []}
                            return [row, *[h for h in hits if h["path"] != path]][:CANDIDATES], [path]
                    if not _HELP.search(key):
                        candidate = self.profiles.match(key)
                        if candidate and (not skills or skills[0] in self.taught[candidate[0]]):
                            intent = candidate
                        # Preserve declared lessons, operations, and exact pages. A broad
                        # method can yield to independent evidence for an installed op.
                        elif ((not hits and not skills) or (hits and hits[0].get("type") == "method")) and not (
                                _OTHER.search(key) or _ADMIN.search(key) or _ADMIN_TASK.search(key)):
                            intent = self.fallback.match(key)
        if intent:
            op, evidence = intent
            teachers = self.taught.get(op)
            page = next((p for p in self.exact.get(op, ()) if self.rows[p].get("node") == "op:" + op), None)
            if teachers and page:
                # The operation and its teacher must both exist in this installation.
                teacher_path = next((s for s in skills if s in teachers), None) or min(teachers, key=self.breadth)
                skills = list(dict.fromkeys([teacher_path, *skills]))[:5]
                order = [teacher_path] if kind == "skill" else [page] if kind == "node" else [page, teacher_path]
                head = [{**shown(self.rows[p]), "matched": evidence, "via": [] if p == page else [page]} for p in order]
                hits = (head + [hit for hit in hits if hit["path"] not in order])[:CANDIDATES]
            else:
                intent = None
        # File names are exact lookups. No code is imported or read during search.
        files = self.filenames.get(key, ())
        if files:
            routing = [(file, [key]) for file in files]
        elif not routing:
            # A different sense of a shared term should not recommend a
            # production skill. Preserve the literal catalogue lookup.
            incompatible = False
            if words & {"clone", "cloning", "fork"} and words & {"git", "repository", "github", "repo"}:
                incompatible = True
            if "bank" in words and words & {"balance", "account", "statement", "transaction"}:
                incompatible = True
            if incompatible and not words & {"audio", "video", "voice", "music", "sound", "render", "animation"}:
                return [], []
            if reference:
                offset = 2 if intent else int(bool(hits and hits[0].get("type") == "op"))
                hits = [h for h in hits if h["path"] != reference["path"]]
                hits.insert(offset, reference)
                hits = hits[:CANDIDATES]
            # A diffuse English brief can match a pair of incidental words
            # in unrelated pages. Require three independent clues in a leading
            # result unless the request supplies a production or guide intent.
            if (not kind and not intent and hits and key not in self.exact and _alias_key(key) not in self.aliases
                    and not _HAN.search(key) and len(_terms(key)) >= 5
                    and not re.search(r"\b(?:voiceovers?|narration|dialogue|ambience|podcasts?|sound|"
                                      r"(?:jpe?g|png|tiff|webp|mp4|wav|flac|obj|stl)s?)\b", key)
                    and not (_PRODUCTION.search(key) or _MEDIA_TASK.search(key) or _DOCUMENT.search(key)
                             or _HELP.search(key) or _EXAMPLE.search(key))):
                function_words = _NEUTRAL | {"her", "his", "its", "mine", "them", "him", "under", "above", "while"}
                if not any(len(_terms(" ".join(row.get("matched", ()))).keys() - function_words) >= 3
                           for row in hits[:3]):
                    return [], []
            return hits, skills
        file, matched = max(routing, key=lambda row: len(row[1]))
        parent = self.companions[file]
        # An exact operation keeps its own teacher. Descriptive briefs can still
        # point straight to a lesson attached to the corresponding skill.
        first_op = hits[0]["title"].casefold() if hits and hits[0].get("type") == "op" else ""
        teacher = self.taught.get(intent[0] if intent else key)
        if first_op and _alias_key(query) in self.aliases:
            teacher = self.taught.get(first_op)
        if teacher and parent not in teacher:
            return hits, skills
        if not kind or kind == "skill":
            row = {**shown(self.rows[parent]), "via": [file], "matched": matched[:12]}
            hits = [hit for hit in hits if hit["path"] != parent]
            at = int(parent in self.taught.get(first_op, ()))
            hits.insert(at, row)
        return hits[:CANDIDATES], list(dict.fromkeys([parent, *skills]))[:5]

    def _rank(self, kind: str | None, query: str, primary) -> tuple[list[dict], list[str]]:
        """Rank independent pages by weighted term coverage, then propagate evidence a single typed hop.
        Keep the best passage per guide, expose supporting paths and never treat suggested skills as read."""
        terms = _terms(query)
        known = {w: math.log1p(len(self.rows) / len(self.postings[w])) for w in terms if w in self.postings}
        if not known or len(terms) - len(known) >= max(2, len(terms) * UNKNOWN):
            return [], []
        scores: dict[str, float] = defaultdict(float)
        covered: dict[str, float] = defaultdict(float)
        matched: dict[str, list[str]] = defaultdict(list)
        for word, weight in known.items():
            for path, boost in self.postings[word].items():
                scores[path] += weight * boost
                covered[path] += weight
                matched[path].append(terms[word])
        total = sum(known.values())
        named_ops = self.aliases.get(_alias_key(query), set())
        direct = self.exact.get(query.casefold(), set()) | named_ops
        # A rare missing term (often the name of a product or format) is
        # evidence too. Long briefs need 30% of the query's total weight
        # together on one page before borrowing a lexical suggestion.
        missing_weight = (len(terms) - len(known)) * math.log1p(len(self.rows))
        if len(terms) >= 5 and not direct and max(covered.values(), default=0) < 0.30 * (total + missing_weight):
            return [], []
        best: dict[str, tuple[float, str]] = {}
        for path, score in scores.items():
            if path not in direct and (covered[path] < FLOOR * total or len(matched[path]) < min(2, len(known))):
                continue
            parent = self.parent.get(path, path)
            score *= covered[path] / total
            if path in direct:
                score += 5 * total
            if self.rows[parent]["kind"] == "skill":
                score *= GUIDE_WEIGHT
            elif self.rows[parent].get("type") == "op":
                score *= 1.15  # break close ties in favour of an engine operation
            best[parent] = max(best.get(parent, (0.0, "")), (score, path))

        # Follow a verifier, replacement or requirement when the brief asks for one. A linked skill is a route
        # to the operation it teaches. Generic hub nodes should not recommend every skill that uses a common tool.
        intent = {"inverse:verifies": "verify" in terms or "measure" in terms,
                  "alternative_to": "replace" in terms, "inverse:alternative_to": "replace" in terms,
                  "inverse:supersedes": "replace" in terms, "requires": "require" in terms or "license" in terms}
        ranked_paths: dict[str, tuple[float, str]] = {}
        for path, (score, source) in best.items():
            row = self.rows[path]
            target = self.skills.get(row["title"], path) if row.get("type") == "skill" and kind != "node" else path
            ranked_paths[target] = max(ranked_paths.get(target, (0.0, "")), (score, source))
        for path in sorted(best, key=lambda p: (-best[p][0], p))[:CANDIDATES]:
            score, source = best[path]
            for relation, other in self.links.get(path, ()):
                row = self.rows[other]
                teaches = (relation == "inverse:uses" and row.get("type") == "skill"
                           and self.rows[path].get("type") == "op")
                if teaches or intent.get(relation):
                    target = self.skills.get(row["title"], other) if row.get("type") == "skill" and kind != "node" else other
                    # "Face replacement" already names the operation. Only promote a
                    # linked alternative above it for a separate replacement request.
                    value = score * (0.85 if teaches else 0.8 if path in named_ops else 1.1)
                    ranked_paths[target] = max(ranked_paths.get(target, (0.0, "")), (value, source))

        results, skills = [], []
        teachers = self.taught.get(query.casefold())
        # Equal scores (every skill a linked operation lends to) fall to the more specialized teacher, then the path.
        order = sorted(ranked_paths, key=lambda p: (-ranked_paths[p][0], self.breadth(p)))
        # An installed operation ID leads a mixed lookup, even when its teachers fill the shortlist.
        # A shortened sentence retried by the resolver has no original primary list.
        if kind is None and teachers and primary:
            operation = "op:" + query.casefold()
            order.sort(key=lambda p: self.rows[p].get("node") != operation)
        for path in order:
            row = self.rows[path]
            if row["kind"] == "skill" and len(skills) < 5 and (not teachers or path in teachers):
                skills.append(path)
            if len(results) < CANDIDATES and (not kind or row["kind"] == kind):
                source = ranked_paths[path][1]
                results.append({**shown(row), "matched": matched[source][:12], "via": [source] if source != path else []})
        # In longer briefs the original field-length-normalized ranker is the stronger
        # signal. Keep its leading answers and use reciprocal ranks to fill the tail.
        # When that ranker abstains, require a strong match in a single passage.
        if len(terms) >= 5 and not direct:
            if not primary:
                if len(known) < len(terms) or max(covered.values(), default=0) < 0.80 * total:
                    return [], []
            else:
                by_path = {row["path"]: row for row in results}
                priority = {}
                for i, row in enumerate(primary[:CANDIDATES]):
                    path = row["path"]
                    evidence = stems(" ".join(str(row.get(key) or "") for key in ("title", "path", "description")))
                    by_path.setdefault(path, {**row, "matched": sorted(stems(query) & evidence)[:12], "via": []})
                    priority[path] = 1 / (3 + i)
                for i, row in enumerate(results):
                    path = row["path"]
                    priority[path] = priority.get(path, 0) + 0.7 / (3 + i)
                head = [row["path"] for row in primary[:3]]
                tail = sorted((p for p in priority if p not in head), key=lambda p: (-priority[p], p))
                results = [by_path[p] for p in (head + tail)[:CANDIDATES]]
                skills = list(dict.fromkeys([row["path"] for row in results if row["kind"] == "skill"] + skills))[:5]
        # The primary ranker can restore an operation that had no lexical skill
        # hit. Keep a direct teacher for its first result ahead of unrelated guides.
        # Merely recommending this path still grants no read receipt.
        if results and results[0].get("type") == "op":
            routes = self.taught.get(results[0]["title"].casefold())
            if routes:
                first = next((s for s in skills if s in routes), min(routes))
                skills = list(dict.fromkeys([first, *skills]))[:5]
        return results, skills


#: The guides beside this file.
GUIDES = Guides(Path(__file__).resolve().parent)


async def _list(host: Any, tenant: Any, path: dict, query: Mapping[str, str], body: Any) -> Any:
    return GUIDES.answer(query.get("kind"), query.get("q"), query.get("budget"), query.get("near"))


async def _get(host: Any, tenant: Any, path: dict, query: Mapping[str, str], body: Any) -> Any:
    return GUIDES.get(query.get("path"))


VERBS = (
    Verb("docs_list", "GET", "/render/docs",
         arguments(kind={"type": "string", "enum": list(KINDS)},
                   q={"type": "string", "description": "A task, keyword, operation or a plain question in "
                      "English (\"what loudness should a short's mix hit?\"). Search titles, aliases, lessons and "
                      "linked concepts. Inspect facts, matches and skills."},
                   budget={"type": "integer", "minimum": 80, "maximum": 4000, "description": "Answer as short cards "
                           "within this many tokens: a plan (skill, style or system page, operations), then each "
                           "page's path, title, one line, why it matched and the pages to read next."},
                   near={"type": "string", "description": "A path docs_list names: answer its typed neighbours "
                         "as cards instead (budget applies; default 600 tokens)."}),
         "render.docs_list.v1",
         "Lists the engine's own skills, documents and worked examples as {start_here, index, guides: [{kind, path, "
         "title, description}]}; kind is doc, skill, example or node (a knowledge-graph node: a method, tool, "
         "format, model, source or verifier, with its typed links). Nodes are listed when asked for by kind or by words. "
         "Search with q for ranked matches with evidence paths and suggested skills; a question also gets facts: [{id, "
         "fact, kind, page, source}], the fact itself with its source and page. Unsure of a creative choice, a setting "
         "or a tool, or do not remember? Ask here in plain words before you guess. Read a relevant SKILL.md before MCP compute. "
         "start_here is the reading order for an agent that is new here. Read any listed path with docs_get. Any key may read, and nothing is metered.",
         "read", "none", call=_list),
    Verb("docs_get", "GET", "/render/docs/get",
         arguments(path={"type": "string", "description": f"A path docs_list names; {SHORT_MAP}, the short map, when absent ({MAP} is the full list)."}),
         "render.docs_get.v1",
         "One file of the engine's guides as {path, media_type, bytes, sha256, text, files}: a document, a skill's "
         "SKILL.md or another of its files, or a file of a worked example; files names the rest of a guide's files when "
         "the path is the guide's own page. Skills list skill_ops. MCP returns skill_receipt for compute. Without a path it answers the short map of them all.",
         "read", "none", call=_get),
)
