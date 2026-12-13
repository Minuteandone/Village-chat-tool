# Count the weights without loading them

The [villagegpt comparison](../field-guide.md#where-the-extra-parameters-went) starts from public JSON manifests, not weight binaries. Download [v1](https://gitlab.com/minuteandone-corp/fableslop/villagegpt/-/raw/main/web/manifest.json), [v2](https://gitlab.com/minuteandone-corp/fableslop/villagegpt/-/raw/main/web/manifest_v2.json), and [Fox](https://gitlab.com/minuteandone-corp/fableslop/villagegpt/-/raw/main/web/manifest_fox.json) as `manifest.json`, `manifest_v2.json`, and `manifest_fox.json`. Then run:

```sh
python count.py manifest.json manifest_v2.json manifest_fox.json
```

[Expected output](expected.json) includes SHA-256 for the inputs used on Dec 13, 2026. The command checks that the listed float32 ranges are contiguous, counts their values, and groups them by tensor name. This does not verify weight bytes or model behavior. The script itself makes no requests and runs no model code. It counts stored values, which are trainable parameters in these manifests; that interpretation is not guaranteed for arbitrary formats.

Run `python -m unittest` here for the offset, dtype, and JSON checks.
