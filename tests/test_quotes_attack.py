"""Attacks on the quotes program with generated quotes: real-looking sentences are cut, joined, swapped, negated and re-signed, and nothing that differs from a whole sentence
(or a run of whole sentences of one paragraph, or a whole table row) may be FOUND.

The check is an independent and slow one, written differently from the program: it walks each paragraph character by character, makes the list of its sentences, and builds every
quote that is allowed (one sentence or more in a row, or a row of a table). A candidate is FOUND by the program only if it is in that set. The random numbers come from a fixed seed,
so every run makes the same candidates; the corpus is invented.
"""
from __future__ import annotations

import random
import re
import unicodedata
import unittest

import test_quotes as tq

HEAD = "Claim holds."
CORPUS = """Section 4. Invoices are payable within 30 days of receipt. The buyer may not withhold any part of the price.

Delivery takes approx. 30 days after the order. The No. 5 rule applies to all orders placed. Pay in full, e.g. the buyer pays the fee.

Visitors must not enter the storage room. Staff may enter the storage room with a key. The stock stands −30 units below the forecast.

The cover is flat 30% of the price. The cover is flat 30 EUR a month. Version 3.5 applies to every buyer of goods.

The buyer shall pay the invoice and may
not withhold any part of it. Late payment is not a breach if the buyer disputes the invoice in good faith.

He wrote: "Pay within 30 days." The next sentence follows here today. Must the buyer pay today? The buyer must pay today! Then it is done.

Name | Units per month
Bronze plan | 20 units per month
Silver plan | 30 units per month
Returns are available to every customer. Exceptions apply | Sale items are excluded.
Returns are available to every customer. Exceptions apply. Ask us | Sale items are excluded. Gift cards too. Always.
Plan | Returns are available to every customer. Exceptions apply. Ask us. | Sale items.

支払いは受領後三十日以内に行うものとする。次の条項は解除について定める。

वह घर से बाहर जाकर राम को देख रहा है। वह रामू को भी देख रहा है।

\u201c\u652f\u6255\u3044\u306f\u53d7\u9818\u5f8c\u4e09\u5341\u65e5\u4ee5\u5185\u306b\u884c\u3046\u3082\u306e\u3068\u3059\u308b\u3002\u201d\u6b21\u306e\u6761\u9805\u306f\u89e3\u9664\u306b\u3064\u3044\u3066\u5b9a\u3081\u308b\u3002

\u300c\u652f\u6255\u3044\u306f\u53d7\u9818\u5f8c\u4e09\u5341\u65e5\u4ee5\u5185\u306b\u884c\u3046\u3082\u306e\u3068\u3059\u308b\u3002\u300d\u300c\u6b21\u306e\u6761\u9805\u306f\u89e3\u9664\u306b\u3064\u3044\u3066\u5b9a\u3081\u308b\u3002\u300d

He said. "Pay in full today." The next one follows here today. She added: "No, the buyer pays later in the year." Then the matter ended.

Die Auskunft folgt heute noch. \u00bbDie Bank schliesst heute um sechs Uhr.\u00ab Danach ist niemand mehr da. Sie sagte: \u201eWir zahlen in 30 Tagen.\u201c Dann ging sie nach Hause.

Payment terms for buyers

See Dr. Smith for the signed copy of the deed. The fee is 10.5 percent of the amount due.

Refunds are not given unless

the goods are faulty. Credit is given for returned goods only if

30 days of delivery have not passed. The kit for buyers includes:

the first part of the kit;

the second part of the kit.

Fees apply. The seller may end the agreement by giving 90 days written notice at any time. Notice must be in writing, and must not be sent by telephone.
"""


CLOSE = "\"')]}\u00bb\u00ab\u203a\u2039\u300d\u300f\uff09\uff3d\uff5d\u3009\u300b\u3011"
OPEN = "\"'([{\u00ab\u00bb\u2039\u203a\u201e\u201a\u300c\u300e\uff08\uff3b\uff5b\u3008\u300a\u3010"


def reference(text):
    """Every quote that is allowed in the text, as a set of strings in the one form: a whole sentence or a run of sentences of one paragraph, or a whole table row.
    A paragraph that goes on where the one before it broke off (no end mark, colon or semicolon there, and a lower-case letter, or a number and a lower-case word, here) is cut off from it."""
    text = unicodedata.normalize("NFC", text).translate({0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"'})
    blocks, paragraph = [], []  # ("p", text) or ("r", row)

    def close():
        if paragraph:
            blocks.append(("p", re.sub(r"\s+", " ", " ".join(paragraph)).strip()))
            paragraph.clear()
    for line in text.replace("\r", "").split("\n"):
        if not line.strip():
            close()
        elif " | " in line:
            close()
            blocks.append(("r", re.sub(r"\s+", " ", line).strip()))
        else:
            paragraph.append(line)
    close()
    allowed = set()
    for n, (kind, one) in enumerate(blocks):
        if kind == "r":
            allowed.add(one)
            continue
        sentences, start, i = [], 0, 0
        while i < len(one):
            c = one[i]
            end = None
            if c in "\u3002\uff01\uff1f\uff61\u0964\u0965":
                end = i + 1
                while end < len(one) and one[end] in CLOSE:
                    end += 1
            elif c in ".!?\u061f\u06d4\u1362" and (i + 1 == len(one) or one[i + 1] in " " + CLOSE):
                j = i + 1
                while j < len(one) and one[j] in CLOSE:
                    j += 1
                k = j
                while k < len(one) and one[k] == " ":
                    k += 1
                m = k
                while m < len(one) and one[m] in OPEN:
                    m += 1
                if j == len(one) or (k > j and not (m < len(one) and (one[m].islower() or one[m].isdigit()))):
                    end = j
            if end is not None:
                sentences.append((start, end))
                start, i = end, end
            else:
                i += 1
        if one[start:].strip():
            sentences.append((start, len(one)))

        def goes_on(block):
            return block[0] == "p" and re.match(r"(\d+([.,]\d+)*\s+)?[^\W\d_]", block[1]) is not None and re.match(r"(\d+([.,]\d+)*\s+)?(\S)", block[1])[3].islower()

        def broken_off(block):
            tail = block[1].rstrip(CLOSE)
            return block[0] == "p" and bool(tail) and tail[-1] not in ".!?\u061f\u06d4\u1362\u3002\uff01\uff1f\uff61\u0964\u0965:;"
        first_cut = n > 0 and broken_off(blocks[n - 1]) and goes_on(blocks[n])
        last_cut = n + 1 < len(blocks) and broken_off(blocks[n]) and goes_on(blocks[n + 1])
        for a in range(len(sentences)):
            for b in range(a, len(sentences)):
                if (a == 0 and first_cut) or (b == len(sentences) - 1 and last_cut):
                    continue
                allowed.add(one[sentences[a][0]:sentences[b][1]].strip())
    return allowed


def long_enough(q):
    unspaced = " " not in q and not any(c.isupper() or c.islower() for c in q)
    return len(q) >= 40 or (len(q.split(" ")) >= 4 and len(q) >= 20) or (unspaced and len(q) >= 10)


class Attack(tq.Base):
    def setUp(self):
        super().setUp()
        self.source("terms", CORPUS)
        self.allowed = reference(CORPUS)

    def candidates(self):
        rng = random.Random(20301231)
        base = sorted(self.allowed)
        out = list(base)
        words = lambda q: q.split(" ")  # noqa: E731
        for q in base:
            w = words(q)
            if len(w) > 2:
                for k in range(1, len(w)):  # every cut at the start and at the end
                    out += [" ".join(w[k:]), " ".join(w[:k])]
                i = rng.randrange(len(w) - 1)
                out.append(" ".join(w[:i] + [w[i + 1], w[i]] + w[i + 2:]))  # swap two words
                out.append(" ".join(w[:i] + ["not"] + w[i:]))  # negate
                out.append(" ".join(x for x in w if x != "not"))  # remove a negation
            out += [q.rstrip(".!?"), q[:-1] if len(q) > 3 else q, q[:rng.randrange(5, max(6, len(q)))], q.replace("30", "-30"), q.replace("30", "+30"), q.replace("30", "−30"),
                    q.replace("-30", "30").replace("−30", "30"), q.replace("30", "31"), q.replace("30 ", "30% "), q.replace("30 ", "30 EUR "), q.replace(" ", "  ", 1)]
        flat = re.sub(r"\s+", " ", unicodedata.normalize("NFC", CORPUS).translate({0x2018: "'", 0x2019: "'", 0x201C: '"', 0x201D: '"'}))
        self.assertEqual([q for q in base if q not in flat], [])  # every allowed quote stands in the text, so that none is left out below
        for q in base:  # every allowed quote with one to three characters more, or fewer, at each edge, as they stand in the text
            for m in re.finditer(re.escape(q), flat):
                for n in (1, 2, 3):
                    out += [flat[max(0, m.start() - n):m.end()], flat[m.start():m.end() + n], q[n:], q[:-n]]
        out += ["Refunds are not given unless the goods are faulty.", "Credit is given for returned goods only if 30 days of delivery have not passed.",
                "Credit is given for returned goods only if", "30 days of delivery have not passed.", "The kit for buyers includes: the first part of the kit;"]
        for _ in range(200):  # two sentences from two places, in either order, and a sentence with the start of another
            a, b = rng.sample(base, 2)
            out += [a + " " + b, a.rstrip(".") + " " + b, a + " " + " ".join(b.split(" ")[:3])]
        return [c for c in dict.fromkeys(re.sub(r"\s+", " ", c).strip() for c in out) if c and '" for: ' not in c and not any(unicodedata.category(x)[0] == "C" for x in c)]

    def run_batch(self, batch):
        lines = ["Sources cited (1): terms", "Quotes: " + ", ".join(f"q{i}" for i in range(len(batch)))] + [tq.q(f"q{i}", "terms", c, HEAD) for i, c in enumerate(batch)] + [HEAD]
        (self.control / "sources" / "quotes.json").unlink(missing_ok=True)
        self.make(self.draft(lines))
        return {e["quote"]: e["result"] for e in self.sheet()["quotes"]}

    def test_nothing_that_is_not_a_whole_sentence_or_row_is_found_and_every_exact_one_is_found_when_it_stands_once(self):
        cands = self.candidates()
        self.assertGreater(len(cands), 800)
        for i in range(0, len(cands), 100):
            results = self.run_batch(cands[i:i + 100])
            for c, result in results.items():
                if result == "FOUND":
                    self.assertIn(c, self.allowed, f"FOUND but not a whole sentence, run of sentences or row: {c!r}")
                elif c in self.allowed and long_enough(c):
                    self.assertIn(result, ("REFUSED",), f"an allowed quote that is long enough was not found: {c!r} {result}")  # refused only for standing in several places
        exact = [c for c in cands if c in self.allowed and long_enough(c)]
        self.assertGreater(len(exact), 25)
        results = {}
        for i in range(0, len(exact), 100):
            results.update(self.run_batch(exact[i:i + 100]))
        stands_once = [c for c in exact if sum(1 for a in self.allowed if a == c) == 1]
        refused = [c for c in exact if results[c] != "FOUND"]
        for c in refused:
            self.assertEqual(results[c], "REFUSED", c)
            self.assertTrue(self.several(c), f"refused although it stands once: {c!r}")
        self.assertGreater(len(stands_once) - len(refused), 20)

    def several(self, quote):
        """Whether the quote is allowed in two places of the corpus: the same words as a sentence, or a run, in two paragraphs, or a sentence that is also a part of a run (counted by the slow way)."""
        places = 0
        for paragraph in re.split(r"\n\s*\n", CORPUS):
            one = re.sub(r"\s+", " ", paragraph)
            places += sum(1 for m in re.finditer(re.escape(quote), one) if quote in reference(paragraph))
        return places > 1


if __name__ == "__main__":
    unittest.main()
