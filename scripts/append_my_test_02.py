import nbformat
from nbformat.v4 import new_markdown_cell, new_code_cell

nb_path = '/home/jeff3/pro-antigravity/graphRAG/RAGU/zzz_ssko_test/my_test_02.ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = nbformat.read(f, as_version=4)

md1 = new_markdown_cell("""# How-to-use

It only takes *one line* to get a graph and already receive reliable answers from LLM""")

code1 = new_code_cell("""# 원본 스크린샷에서는 await가 빠져있어서 코루틴 객체만 반환되었습니다.
# 실제 그래프 빌드를 실행하기 위해 await를 추가합니다.
await knowledge_graph.build_from_docs(docs)""")

md2 = new_markdown_cell("""So, we have a graph built from several pages of the UN website. Let's try asking a question:""")

code2 = new_code_cell("""query_1 = "Is space exploration regulated by international law?"
query_2 = "What legal instruments help the UN protect human rights?"
query_3 = \"\"\"Who comprises the UN Secretariat,
         and what are their respective responsibilities?\"\"\"""")

code3 = new_code_cell("""local_search = LocalSearchEngine(llm=llm, knowledge_graph=knowledge_graph, embedder=embedder)
local_answer = await local_search.a_query(query_1, use_summary=True, use_chunks=True)
print(local_answer.response)""")

nb.cells.extend([md1, code1, md2, code2, code3])

with open(nb_path, 'w', encoding='utf-8') as f:
    nbformat.write(nb, f)
