# Excluded from this public package / المستبعد من الحزمة العامة

Source bundle: `JEPA-GLN-V3-CPU-Evidence.zip` (43,539,313 bytes,
SHA-256 `e275ce3fa18989c183b323aca4195887deee00c9596f5e2d8ff8e2c62c67cf6e`,
764 files, 142,229,628 bytes uncompressed). No code from the bundle was
executed during packaging. Secret-pattern scan over text files: zero hits.

| Excluded | Size | Why |
|---|---:|---|
| `phase3/weights/` (10 frozen `.npz` weights) | 95,800 B | Frozen weights are not published by default; pending the project owner's explicit decision. Hash register kept at `phase3/weights.sha256`. |
| `cpu_gate/runs/` (raw run streams, proofs, receipts) | 140,985,901 B | Size; summarized records and logs are included instead. |
| `cpu_gate/bin/` (compiled `.so`, generated C/Lean) | 248,075 B | Compiled binaries are not published; source is included. Do not execute archived binaries on other hosts. |
| `FILES.sha256` (bundle-wide checksum register) | 78,880 B | Covers excluded files, so it cannot verify this public subset. |
| `reproduce.sh` at bundle root | 384 B | Kept as `evidence/reproduce-full-bundle.sh`; it requires the full private bundle including weights and raw runs. |

الأوزان المجمدة مستبعدة لحين قرار صريح من صاحب المشروع، ومجرى
التشغيل الخام والملفات المصرّفة مستبعدة للحجم والأمان. إعادة عد
الأدلة الكاملة تحتاج الحزمة الخاصة الكاملة.
