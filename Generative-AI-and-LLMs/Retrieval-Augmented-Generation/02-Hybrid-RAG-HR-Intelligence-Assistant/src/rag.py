import hashlib
import re
from .config import PDF, INDEX, EMBEDDING_MODEL

def chunk_pages(pages, target=1800):
    """Split at line-start policy headers and preserve actual page provenance."""
    chunks=[]; policy="INTRO"; pieces=[]
    def flush():
        if not pieces: return
        # Split long policies into overlapping word windows within each chunk.
        tokens=[(word,page) for line,page in pieces for word in line.split()]
        start=0
        while start<len(tokens):
            end=start; size=0
            while end<len(tokens) and (size+len(tokens[end][0])+1<=target or end==start):
                size+=len(tokens[end][0])+1; end+=1
            segment=tokens[start:end]; page1=segment[0][1]; page2=segment[-1][1]
            chunks.append({"policy_id":policy,"page":str(page1) if page1==page2 else f"{page1}-{page2}",
                           "text":" ".join(word for word,_ in segment)})
            if end==len(tokens): break
            start=max(start+1,end-20)
        pieces.clear()
    for page,text in pages:
        for line in (text or "").splitlines():
            line=line.strip()
            if not line or re.fullmatch(r"Northbridge Data Ltd.*Page\s+\d+\s+of\s+\d+",line): continue
            header=re.match(r"^\[(POL-\d+)\]\s+\S",line)
            if header:
                flush(); policy=header.group(1)
            pieces.append((line,page))
    flush()
    if not chunks: raise ValueError("No extractable text. Check the PDF or use OCR.")
    return chunks

def embed(client, texts, batch_size=16):

    if batch_size <= 0 or any(
        not isinstance(x, str) or not x.strip()
        for x in texts
    ):
        raise ValueError("Invalid embedding input.")

    results = []

    for offset in range(0, len(texts), batch_size):

        batch = texts[offset:offset + batch_size]

        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=batch
        )

        # Handle missing zero index in Gemini response
        def get_index(item):
            return item.index if item.index is not None else 0

        ordered = sorted(response.data, key=get_index)

        # Validate embedding indices
        if [get_index(x) for x in ordered] != list(range(len(batch))):
            raise ValueError("Embedding response index mismatch.")

        results.extend(item.embedding for item in ordered)

    if len({len(x) for x in results}) > 1:
        raise ValueError("Embedding dimensions differ.")

    return results

def build_index(client,pdf=PDF):
    import chromadb
    from pypdf import PdfReader
    if not pdf.is_file(): raise FileNotFoundError(f"Copy the existing handbook here: {pdf}")
    key=hashlib.sha256(pdf.read_bytes()+EMBEDDING_MODEL.encode()+b"policy-v1").hexdigest()[:24]
    database=chromadb.PersistentClient(path=str(INDEX))
    collection=database.get_or_create_collection("handbook_"+key,metadata={"hnsw:space":"cosine"})
    pages=[(i,p.extract_text() or "") for i,p in enumerate(PdfReader(pdf).pages,1)]
    chunks=chunk_pages(pages)
    if collection.count()!=len(chunks):
        vectors=embed(client,[x["text"] for x in chunks])
        collection.upsert(ids=[str(i) for i in range(len(chunks))],
                          documents=[x["text"] for x in chunks],embeddings=vectors,
                          metadatas=[{"policy_id":x["policy_id"],"page":x["page"]} for x in chunks])
    return collection

def retrieve(client,collection,question,k=5,max_distance=0.55):
    if k<1 or collection.count()==0: return []
    result=collection.query(query_embeddings=embed(client,[question]),
                            n_results=min(k,collection.count()))
    return [{"text":doc,"policy_id":meta["policy_id"],"page":meta["page"],"distance":dist}
            for doc,meta,dist in zip(result["documents"][0],result["metadatas"][0],result["distances"][0])
            if dist<=max_distance]

def format_context(hits):
    return "\n\n".join(f"[{h['policy_id']}, PDF page {h['page']}]\n{h['text']}" for h in hits)
