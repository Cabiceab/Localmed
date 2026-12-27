#!/usr/bin/env python3
"""Emisor offline de licencias Localmed (Ed25519).

La clave privada NUNCA debe distribuirse ni commitearse.
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    PublicFormat,
    load_pem_private_key,
)


def canonical_payload(payload: dict) -> bytes:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def cmd_keygen(args: argparse.Namespace) -> None:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    private = Ed25519PrivateKey.generate()
    priv_path = out / "private.pem"
    pub_path = out / "public.pem"
    priv_path.write_bytes(
        private.private_bytes(Encoding.PEM, PrivateFormat.PKCS8, NoEncryption())
    )
    pub_path.write_bytes(
        private.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
    )
    priv_path.chmod(0o600)
    print(f"Clave privada: {priv_path}")
    print(f"Clave pública: {pub_path}")
    print("Copie solo public.pem a src/core/localmed/keys/. No distribuya private.pem.")


def cmd_sign(args: argparse.Namespace) -> None:
    private = load_pem_private_key(Path(args.key).read_bytes(), password=None)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    expires = None
    if args.days:
        expires = (now + timedelta(days=args.days)).isoformat()
    modules = [m.strip() for m in args.modules.split(",") if m.strip()]
    payload = {
        "license_id": args.license_id,
        "holder": args.holder,
        "plan": args.plan,
        "trial": args.plan == "trial" or args.trial,
        "modules": modules,
        "seats": args.seats,
        "issued_at": now.isoformat(),
        "expires_at": expires,
    }
    signature = base64.b64encode(private.sign(canonical_payload(payload))).decode("ascii")
    license_obj = {"payload": payload, "signature": signature}
    dest = Path(args.out)
    dest.write_text(json.dumps(license_obj, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Licencia escrita en {dest}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Emisor de licencias Localmed")
    sub = parser.add_subparsers(dest="cmd", required=True)

    keygen = sub.add_parser("keygen", help="Genera un par de claves Ed25519")
    keygen.add_argument("--out", default="tools/license-issuer/keys")
    keygen.set_defaults(func=cmd_keygen)

    sign = sub.add_parser("sign", help="Firma un archivo de licencia")
    sign.add_argument("--key", required=True, help="Ruta a private.pem")
    sign.add_argument("--out", required=True)
    sign.add_argument("--holder", default="Médico de prueba")
    sign.add_argument("--license-id", default="LIC-TRIAL-001")
    sign.add_argument("--plan", default="trial", choices=["trial", "subscription", "perpetual"])
    sign.add_argument("--modules", default="medicina-interna,cirugia-general,radiologia,pediatria,ginecologia_obstetricia")
    sign.add_argument("--days", type=int, default=30)
    sign.add_argument("--seats", type=int, default=1)
    sign.add_argument("--trial", action="store_true")
    sign.set_defaults(func=cmd_sign)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
