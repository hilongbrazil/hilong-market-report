"""Li Marcitao — acesso ao banco do Centro de Operações (Supabase Hilong Operation) pelas funções do agente.
Uso:
  LM_KEY=<chave> python3 lm_db.py fila                 -> imprime a fila (JSON) de hl_bd_oportunidades
  LM_KEY=<chave> python3 lm_db.py salvar dados.json    -> grava/atualiza uma oportunidade (ou uma lista delas)
  LM_KEY=<chave> python3 lm_db.py decidir <num> aprovar|recusar <e-mail do remetente>
                                                       -> registra a decisão vinda por resposta de e-mail, com o aprovador
                                                       (só marcio.vianna@hilonggroup.com ou likewei@hilonggroup.com; o banco confere)
                                                       (só muda oportunidades pendentes; imprime o status final)
  LM_KEY=<chave> python3 lm_db.py links pedidos.json    -> links dos botões das listas diárias
                                                       (lista [{num, email: "marketing"|"trade", pessoa: "Marketing"|"Trade",
                                                        acao: interesse|sem_interesse}] -> mesma lista com "token")
  LM_KEY=<chave> python3 lm_db.py interesses           -> cliques dos times ainda não tratados (JSON, com "time": marketing|trade)
  LM_KEY=<chave> python3 lm_db.py avisados <id> [<id> ...]  -> marca esses cliques como avisados
Campos aceitos em salvar: num (obrigatório), objeto (obrigatório se for nova), cliente, resumo (nome curto em inglês),
linha, sumario, visao, aderencia (alta|média), prazo ("DD/MM/AAAA HH:MM"), end_date (AAAA-MM-DD), end_hour,
locais ([{"nome","uf","lat","lon"}]), email_enviado, email_enviado_em, resend_id, drive_url, encerrada,
mudanca_prazo ({"from","to","detected_at"}), obs_pipeline (observação no pipeline do Corporate and Strategic),
ref_resumo ("AAAA-MM-DD#n": número da oportunidade no e-mail-resumo do dia), i18n ({"en": {"objeto","sumario","visao"},
"zh": {...}}), tipo (servico|produto|ambos), ambiente (onshore|offshore|ambos), tem_ppu (true|false),
cadeia (upstream|midstream|downstream), ppu_arquivos (lista de nomes), lista_mkt_em / lista_trade_em (data do primeiro envio
na lista diária do Marketing / do Trade), docs_mkt_em / docs_trade_em (data do envio dos documentos técnicos e da PPU ao time
que clicou "Interested"), china_enviado_em (antigo: primeiro envio na lista única da China) e i18n_pipeline ({"en": {"n": ...}, "zh": {"n": ...}}: tradução da observação no pipeline).
O status (pending/approved/rejected) e o aprovador (decidido_por, decidido_nome, decidido_em) só mudam pela aprovação no Centro ou por decidir."""
import json, os, subprocess, sys

URL = "https://wmekochxazvxcghykcgg.supabase.co/rest/v1/rpc/"
ANON = "sb_publishable_bo_mVtJ6PmBfmaRsxnKxIQ_MmfqjmYF"   # chave pública publicável (a mesma do site; desde 09/12/2026 no lugar da anon antiga)


def call(fn, body):
    r = subprocess.run(["curl", "-sS", "--max-time", "60", "-w", "\n%{http_code}", "-X", "POST", URL + fn,
                        "-H", "apikey: " + ANON, "-H", "Authorization: Bearer " + ANON,
                        "-H", "Content-Type: application/json", "--data-binary", "@-"],
                       input=json.dumps(body), capture_output=True, text=True)
    out, _, code = r.stdout.rpartition("\n")
    if r.returncode or not code.startswith("2"):
        sys.exit(f"ERRO {fn}: HTTP {code or r.returncode} {out[:300]} {r.stderr[:200]}")
    return json.loads(out) if out.strip() else None


def main():
    key = os.environ.get("LM_KEY")
    if not key:
        sys.exit("ERRO: defina LM_KEY")
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "fila":
        print(json.dumps(call("hl_lm_fila", {"p_chave": key}), ensure_ascii=False, indent=1))
    elif cmd == "salvar":
        data = json.load(open(sys.argv[2], encoding="utf-8"))
        for item in (data if isinstance(data, list) else [data]):
            print("ok", call("hl_lm_salvar", {"p_chave": key, "p": item}))
    elif cmd == "decidir" and len(sys.argv) == 5 and sys.argv[3] in ("aprovar", "recusar"):
        print(sys.argv[2], call("hl_lm_decidir", {"p_chave": key, "p_num": sys.argv[2], "p_aprovar": sys.argv[3] == "aprovar", "p_quem": sys.argv[4]}))
    elif cmd == "links":
        print(json.dumps(call("hl_lm_links", {"p_chave": key, "p": json.load(open(sys.argv[2], encoding="utf-8"))}), ensure_ascii=False, indent=1))
    elif cmd == "interesses":
        print(json.dumps(call("hl_lm_interesses", {"p_chave": key}), ensure_ascii=False, indent=1))
    elif cmd == "avisados" and len(sys.argv) > 2:
        print("avisados", call("hl_lm_interesses_avisados", {"p_chave": key, "p_ids": [int(x) for x in sys.argv[2:]]}))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
