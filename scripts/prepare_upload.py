#!/usr/bin/env python3
"""Print unsigned Telegraph eval-pool upload details. Never signs or sends."""
import argparse, hashlib, json, pathlib, secrets
p=argparse.ArgumentParser();p.add_argument('--submitter',required=True,help='public Ethereum address that will sign');p.add_argument('--nonce',default=secrets.token_hex(16));a=p.parse_args()
root=pathlib.Path(__file__).resolve().parent.parent;body=(root/'evalpool/code-review-general.jsonl').read_bytes();sha=hashlib.sha256(body).hexdigest()
msg='\n'.join(['Telegraph eval-pool submission v1','intent_id: CODE_REVIEW_GENERAL',f'body_sha256: {sha}',f'nonce: {a.nonce}','chain_id: 11155111'])
print(json.dumps({'endpoint':f'https://devnode.telegraphprotocol.com/api/evalpool/submissions?intent_id=CODE_REVIEW_GENERAL&submitter={a.submitter}','headers':{'Content-Type':'application/x-ndjson','X-Evalpool-Nonce':a.nonce,'X-Evalpool-Signature':'<EIP-191 personal_sign of message>'},'message_to_sign':msg,'body_file':'evalpool/code-review-general.jsonl','body_sha256':sha,'rows':len(body.splitlines())},indent=2))
