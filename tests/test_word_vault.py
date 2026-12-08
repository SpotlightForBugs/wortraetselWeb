import unittest

from cryptography.fernet import InvalidToken

import word_vault


class WordVaultTests(unittest.TestCase):
    def test_encrypted_word_is_not_plaintext_and_round_trips(self):
        word = "aalraeucherei"
        encrypted = word_vault.encrypt_word(word, "test-secret")

        self.assertNotIn(word, encrypted)
        self.assertEqual(word_vault.decrypt_word(encrypted, "test-secret"), word)

    def test_wrong_secret_cannot_decrypt_word(self):
        encrypted = word_vault.encrypt_word("haus", "test-secret")

        with self.assertRaises(InvalidToken):
            word_vault.decrypt_word(encrypted, "different-secret")

    def test_room_answers_are_encrypted_in_storage_and_decoded_for_use(self):
        room = {
            "word": "cat",
            "state": "finished",
            "result": {"word": "Cat", "status": "won"},
        }

        stored = word_vault.encrypt_room_words(room, "test-secret")
        self.assertNotIn("word", stored)
        self.assertNotIn("word", stored["result"])
        self.assertNotIn("cat", repr(stored))
        self.assertNotIn("Cat", repr(stored))
        self.assertEqual(word_vault.decrypt_room_words(stored, "test-secret"), room)


if __name__ == "__main__":
    unittest.main()
