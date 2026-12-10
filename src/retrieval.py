import frontmatter
import faiss
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from .config import EMBED_MODEL, DOC_DIR


class Retriever:
    def __init__(self, split_by_subsection: bool = True):
        self.model = SentenceTransformer(EMBED_MODEL)
        self.split_by_subsection = split_by_subsection
        self.chunks = []
        self.index = None
        self._build_index()

    def _load_documents(self):
        docs = []
        for md_file in Path(DOC_DIR).glob("*.md"):
            post = frontmatter.load(md_file)
            meta = post.metadata
            status = str(meta.get("status", "")).lower()
            if meta.get("superseded") is True or "superseded" in status:
                continue
            for sec_title, sec_text in self._split(post.content):
                docs.append({
                    "text": sec_text,
                    "doc_id": meta["doc_id"],
                    "title": meta["title"],
                    "team": meta["team"],
                    "section": sec_title,
                    "version": meta.get("version", "1"),
                })
        return docs

    def _split(self, content):
        if self.split_by_subsection:
            return self._split_by_subsection(content)
        return self._split_by_section(content)

    def _split_by_section(self, content):
        lines = content.split("\n")
        sections, cur_t, cur_l = [], "Introduction", []
        for line in lines:
            if line.startswith("## ") and not line.startswith("### "):
                if cur_l:
                    sections.append((cur_t, "\n".join(cur_l).strip()))
                cur_t, cur_l = line[3:].strip(), []
            else:
                cur_l.append(line)
        if cur_l:
            sections.append((cur_t, "\n".join(cur_l).strip()))
        return sections

    def _split_by_subsection(self, content):
        lines = content.split("\n")
        out = []
        parent = "Introduction"
        buf_title = None
        buf = []

        def flush():
            if buf_title and buf:
                out.append((f"{parent} > {buf_title}", "\n".join(buf).strip()))
            elif parent != "Introduction" and buf and buf_title is None:
                body = "\n".join(buf).strip()
                if body:
                    out.append((parent, body))

        for line in lines:
            if line.startswith("## ") and not line.startswith("### "):
                flush()
                buf_title, buf = None, []
                parent = line[3:].strip()
            elif line.startswith("### "):
                flush()
                buf_title, buf = line[4:].strip(), []
            else:
                buf.append(line)
        flush()
        if not out:
            return self._split_by_section(content)
        return out

    def _build_index(self):
        self.chunks = self._load_documents()
        texts = [c["text"] for c in self.chunks]
        emb = self.model.encode(texts, normalize_embeddings=True).astype(np.float32)
        self.index = faiss.IndexFlatIP(emb.shape[1])
        self.index.add(emb)

    def search(self, query, allowed_teams, top_k=5):
        mask = [i for i, c in enumerate(self.chunks) if c["team"] in allowed_teams]
        if not mask:
            return []
        sub = self.model.encode(
            [self.chunks[i]["text"] for i in mask],
            normalize_embeddings=True,
        ).astype(np.float32)
        sub_index = faiss.IndexFlatIP(sub.shape[1])
        sub_index.add(sub)
        q = self.model.encode([query], normalize_embeddings=True).astype(np.float32)
        scores, idxs = sub_index.search(q, min(top_k, len(mask)))
        out = []
        for score, idx in zip(scores[0], idxs[0]):
            if idx < 0:
                continue
            c = self.chunks[mask[idx]].copy()
            c["score"] = float(score)
            out.append(c)
        return out

    def get_section(self, doc_id, section, allowed_teams):
        for c in self.chunks:
            if c["doc_id"] == doc_id and c["section"] == section and c["team"] in allowed_teams:
                return c
        return None

    def list_sources(self, allowed_teams):
        seen, out = set(), []
        for c in self.chunks:
            if c["team"] in allowed_teams and c["doc_id"] not in seen:
                seen.add(c["doc_id"])
                out.append({"doc_id": c["doc_id"], "title": c["title"], "team": c["team"]})
        return out


_retriever = None


def get_retriever():
    global _retriever
    if _retriever is None:
        _retriever = Retriever(split_by_subsection=True)
    return _retriever