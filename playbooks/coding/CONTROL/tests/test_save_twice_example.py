"""An example of quality test T16 (`BOOTSTRAP/QUALITY_BASELINE.md`): every save of the suite runs twice.

The service is invented and has no network: a small notebook with an insert, a conditional update and a one-time send.
`twice` is the helper to copy: it makes a call, makes it again with the same arguments, and returns both answers.
Each unprotected version below is a planted fault; the helper must catch it, or it proves nothing.
"""
import unittest


class Notebook:
    """The protected service. The form makes the id of an insert; a send takes its one-time key first and keeps it for an hour."""

    def __init__(self):
        self.rows, self.sent, self.keys = {}, [], {}

    def insert(self, row_id, text, user='ann'):
        row = self.rows.setdefault(row_id, {'text': text, 'version': 1, 'user': user})
        return 'saved' if (row['user'], row['text']) == (user, text) else 'refused'   # the id is only the client's claim

    def update(self, row_id, expected, text):
        row = self.rows[row_id]
        if row['text'] == text:
            return 'done'                              # its own fresh change is already in place
        if row['text'] != expected:
            return 'changed by somebody else'
        row['text'], row['version'] = text, row['version'] + 1
        return 'saved'

    def send(self, key, to, now=0):
        if key in self.keys:                           # a repeat never sends: the earlier result, or, once the key
            result, expires = self.keys[key]           # has expired, this project's safe default of no send
            if result == 'unknown':
                return 'unknown'                       # key taken, crash before the answer: never "not sent"
            return result if now < expires else 'not sent: the key has expired'
        self.keys[key] = ('sent', now + 3600)
        self.sent.append(to)
        return 'sent'


class Careless(Notebook):
    """Planted faults: the server makes the id, the update compares only with the old value, the key is written after the send."""

    def insert(self, row_id, text):
        self.rows[len(self.rows)] = {'text': text, 'version': 1}
        return 'saved'

    def update(self, row_id, expected, text):
        row = self.rows[row_id]
        if row['text'] != expected:
            return 'changed by somebody else'
        row['text'], row['version'] = text, row['version'] + 1
        return 'saved'

    def send(self, key, to, now=0):
        self.sent.append(to)
        self.keys[key] = ('sent', now + 3600)
        return 'sent'


def twice(call, *args):
    """Run one save twice with the same arguments, as a browser does when its connection breaks. Returns both answers."""
    return call(*args), call(*args)


class SaveTwiceTests(unittest.TestCase):
    def test_an_insert_with_the_forms_id_makes_one_row(self):
        book = Notebook()
        self.assertEqual(twice(book.insert, 'form-1', 'milk'), ('saved', 'saved'))
        self.assertEqual(len(book.rows), 1)

    def test_a_conditional_update_that_finds_its_own_change_counts_as_done(self):
        book = Notebook()
        book.insert('form-1', 'milk')
        self.assertEqual(twice(book.update, 'form-1', 'milk', 'oat milk'), ('saved', 'done'))
        self.assertEqual(book.rows['form-1']['version'], 2)

    def test_a_real_change_by_somebody_else_is_still_reported(self):
        book = Notebook()
        book.insert('form-1', 'milk')
        book.rows['form-1']['text'] = 'bread'
        self.assertEqual(book.update('form-1', 'milk', 'oat milk'), 'changed by somebody else')

    def test_a_send_goes_out_once_and_the_repeat_shows_the_earlier_result(self):
        book = Notebook()
        self.assertEqual(twice(book.send, 'key-1', 'ann@example.test'), ('sent', 'sent'))
        self.assertEqual(book.sent, ['ann@example.test'])

    def test_a_repeat_after_the_key_expired_does_not_send(self):
        book = Notebook()
        book.send('key-1', 'ann@example.test', now=0)
        self.assertEqual(book.send('key-1', 'ann@example.test', now=3601), 'not sent: the key has expired')
        self.assertEqual(book.sent, ['ann@example.test'])

    def test_the_same_id_with_other_content_or_from_somebody_else_is_refused(self):
        book = Notebook()
        book.insert('form-1', 'milk')
        self.assertEqual(book.insert('form-1', 'bread'), 'refused')
        self.assertEqual(book.insert('form-1', 'milk', user='bob'), 'refused')
        self.assertEqual(book.rows['form-1']['text'], 'milk')

    def test_a_repeat_after_a_send_with_an_unknown_outcome_is_unknown_and_sends_nothing(self):
        book = Notebook()
        book.keys['key-1'] = ('unknown', 3600)                  # the key was taken, then the service crashed
        self.assertEqual(book.send('key-1', 'ann@example.test', now=10), 'unknown')
        self.assertEqual(book.sent, [])

    def test_the_helper_catches_each_planted_fault(self):
        book = Careless()
        twice(book.insert, 'form-1', 'milk')
        self.assertEqual(len(book.rows), 2)                     # two rows while the page said "saved" twice
        self.assertEqual(twice(book.update, 0, 'milk', 'oat milk')[1], 'changed by somebody else')
        twice(book.send, 'key-1', 'ann@example.test')
        self.assertEqual(len(book.sent), 2)                     # sent twice


if __name__ == '__main__':
    unittest.main()
