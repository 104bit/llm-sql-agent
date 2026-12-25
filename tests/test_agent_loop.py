"""Ajan döngüsünü sahte bir LLM ile uçtan uca çalıştırır. API anahtarı gerekmez."""

import main
from src import agents


def run(monkeypatch, config, sql_answers):
    """Programı bir soruyla çalıştırır, LLM'e giden tüm prompt'ları döndürür."""
    prompts, sql_answers = [], iter(sql_answers)

    def fake_llm(prompt):
        prompts.append(prompt)
        if "SQL uzmanısın" in prompt:
            return next(sql_answers)
        return "YETERLİ" if "denetçisin" in prompt else "özet"

    questions = iter(["Müşterileri listele", "q"])
    monkeypatch.setattr(agents, "call_llm", fake_llm)
    monkeypatch.setattr(agents, "CONFIG", config)
    monkeypatch.setattr(main, "Database", lambda: main_database(config))
    monkeypatch.setattr("builtins.input", lambda _: next(questions))
    main.main()
    return prompts


def main_database(config):
    from src.database import Database
    return Database(config)


def test_error_is_fed_back_and_fixed(monkeypatch, capsys, config):
    prompts = run(monkeypatch, config, ["SELECT isim FROM customers", "SELECT name FROM customers"])
    coder_prompts = [p for p in prompts if "SQL uzmanısın" in p]
    assert len(coder_prompts) == 2
    assert "no such column: isim" in coder_prompts[1]
    assert "Zeynep" in capsys.readouterr().out


def test_rows_are_not_sent_to_llm(monkeypatch, config):
    prompts = run(monkeypatch, config, ["SELECT name, email FROM customers"])
    assert "satır sayısı: 5" in prompts[-1]
    assert "Zeynep" not in "".join(prompts)


def test_gives_up_after_three_attempts(monkeypatch, capsys, config):
    run(monkeypatch, config, ["DELETE FROM customers"] * 3)
    assert "Ajan bu sorunu çözemedi" in capsys.readouterr().out
