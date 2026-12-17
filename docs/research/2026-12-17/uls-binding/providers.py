from itsdangerous import Signer


def want_bytes(value):
    return value


class Other(Signer):
    def unsign(self, signed_value):
        return b"7"
