"""The TLS chain supplements under _meta/tls-chain/ (corpus-toolkit ADR-0012).

A supplement completes a chain for ONE named host whose server omits its intermediate. These
tests keep the directory honest offline: the toolkit loads every file, each holds exactly one
certificate that is not a root, and each says in its own header where it came from.
"""
import pathlib
import ssl

from corpus_toolkit.sources import tls

META = pathlib.Path(__file__).resolve().parent.parent / "_meta"
FILES = sorted((META / "tls-chain").glob("*.pem"))


def test_the_toolkit_loads_one_context_per_supplement_file():
    assert FILES, "no supplement files found"
    assert sorted(tls.load(META)) == [f.stem for f in FILES]


def test_each_supplement_is_one_intermediate_and_never_a_root():
    for f in FILES:
        probe = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        probe.load_verify_locations(cafile=str(f))
        certs = probe.get_ca_certs()
        assert len(certs) == 1, f.name
        assert certs[0]["subject"] != certs[0]["issuer"], f.name


def test_each_supplement_records_its_host_source_and_measurement():
    for f in FILES:
        head = f.read_text().split("-----BEGIN CERTIFICATE-----")[0]
        assert f"# TLS chain supplement for {f.stem}\n" in head, f.name
        assert "Retrieved " in head and "http://" in head, f.name
        assert "this intermediate ALONE, no root   REFUSED" in head, f.name
