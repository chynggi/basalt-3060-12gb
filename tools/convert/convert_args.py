"""convert.py's argparse defaults, so a test can stand in for the parsed command line.

Every check in convert() reads the namespace the parser builds, so a test that
hands it a hand-written object has to carry every field - including the ones a
later option added (dense_q8_0 and no_draft broke 82 tests this way). Start from
these defaults and override what the test sets.
"""

DEFAULTS = dict(
    chat_template=None, checkpoint=None, compat_bf16=False, dense_q6k=False, dense_q8_0=False,
    dflash2=None, dfly=None, draft_vocab=None, drafter=None, dry_run=False, dspark=None, exl3=None,
    experts_mxfp8=None, force=False, gguf=None, head=None, hf_dir=None, into=None, mlp_nvfp4=False,
    mmproj=None, mtp_dense=None, mtp_source=None, name=None, ngram_from_base=False, no_draft=False,
    no_vision=False, nvfp4=False, out=None, ple_q=None, requant_dense_q6k=None, roll_back=False,
    sections_from=None, stream_shards=False, trunk=None, trunk_bf16=False, undo_dir=None, verify=None,
    workers=16,
)


def args(**kw):
    """A stand-in for the parsed command line: every default convert.py reads, overridden by kw."""
    return type("A", (), dict(DEFAULTS, **kw))()
