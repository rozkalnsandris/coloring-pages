"""Fixed-root production admission for the shared reservation state machine.

The coordinator supplies independently observed host lock identity; the worker
opens and acquires that existing inode itself. No provision/install API.
"""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import stat

import coloring_pages_replacement_reservation_v1 as reservation

ROOT = Path('/srv/coloring-pages-content')
LOCK = ROOT / 'state/drive-ingest/.lock'
ADMIN_EVIDENCE = 'state/admin-publish/page-replacement-evidence'
CONFIRMATION_SCHEMA = 'production-admin-confirmation-v2'


def lock_identity():
    reservation.require(os.geteuid() != 0 and ROOT.resolve(strict=True) == ROOT,
                        'unsafe production root or user')
    for path in (ROOT, ROOT / 'state', LOCK.parent):
        info = path.lstat()
        reservation.require(stat.S_ISDIR(info.st_mode)
                            and (info.st_uid, info.st_gid) == (os.geteuid(), os.getegid())
                            and not stat.S_IMODE(info.st_mode) & 0o022,
                            'unsafe production ancestor')
    info = reservation.identity(LOCK, os.geteuid(), os.getegid(), 0o600)
    reservation.require(info.st_size == 0 and LOCK.resolve(strict=True) == LOCK,
                        'unsafe production lock')
    return {'device': info.st_dev, 'inode': info.st_ino,
            'uid': info.st_uid, 'gid': info.st_gid}


def validate_expected(expected):
    reservation.require(type(expected) is dict and set(expected) == {'device','inode','uid','gid'}
                        and all(type(v) is int and v >= 0 for v in expected.values())
                        and expected['uid'] > 0 and expected['inode'] > 0
                        and lock_identity() == expected, 'host/container lock identity drift')


@contextmanager
def locked_production_store(expected):
    validate_expected(expected)
    fd = os.open(LOCK, os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC)
    store = None
    try:
        info = os.fstat(fd)
        reservation.require((info.st_dev, info.st_ino) == (expected['device'], expected['inode']),
                            'opened production lock drift')
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        validate_expected(expected)
        store = reservation.LockedStore(LOCK, expected['uid'], expected['gid'], fd)
        store.check()
        yield store
        store.check()
        validate_expected(expected)
    finally:
        if store is not None:
            store.fd = None
        os.close(fd)
