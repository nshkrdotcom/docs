#!/usr/bin/env python3
"""Independent, local-only counterexamples for the uploaded 2026-11-28 skeleton.
Usage: python3 reproduce.py /path/to/extracted/snakebridge
Requires Python 3.10+ and installed grpcio/protobuf for the lease probe.
Does not launch OS-managed workers or change repository sources.
"""
import asyncio
import inspect
import pathlib
import sys
import time

root = pathlib.Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root / 'apps/snakebridge/priv/python'), str(root / 'core/snakebridge_runtime/priv/python')]
from snakebridge_guest import Guest, Handle
from snakebridge_channel import wire


def scope():
    return dict(authority_id='authority', authority_epoch='epoch', worker_id='worker', incarnation_id='incarnation', id='scope', owner_id='owner', generation=0, pool=None)


def request(name, payload, bound=None, number=1):
    return dict(request_id=f'r{number}', attempt_id=f'a{number}', budget_ms=2000, scope=bound,
                trace=dict(trace_id='trace', span_id='span', parent_span_id=None, metadata={}),
                operation=dict(namespace='snakebridge.python/1', name=name, payload=payload))


def kwargs_order(**kwargs):
    return list(kwargs)


def kwargs_payload():
    return dict(module=__name__, path=['kwargs_order'], args=[], kwargs={'z': 1, 'a': 2})


def new_async_generator():
    async def items():
        yield 1
    global activity
    activity = items()
    return activity


def report(name, details):
    print(f'[{name}] {details}', flush=True)


def probe_order():
    original = {'z': 1, 'a': 2}
    encoded = wire.encode_value(original)
    decoded = wire.decode_value(encoded)
    report('PY-01 dictionary order', f'before={list(original)} after={list(decoded)}; equality={original == decoded}')
    assert list(original) != list(decoded)
    guest = Guest('worker', 'incarnation')
    req = request('call', kwargs_payload())
    local = guest.execute(req)['value']
    remote_shape = guest.execute(wire.decode_request(wire.encode_request(req)))['value']
    report('PY-01 kwargs order', f'direct={local} wire_roundtrip={remote_shape}')
    assert local != remote_shape


def probe_asyncgen():
    guest = Guest('worker', 'incarnation')
    bound = scope()
    guest.open_scope(bound)
    try:
        outcome = guest.execute(request('call', dict(module=__name__, path=['new_async_generator'], args=[], kwargs={}), bound))
        value = outcome['value']
        report('PY-03 async generator', f'awaitable={inspect.isawaitable(activity)} status={outcome["status"]} handle_kind={getattr(value, "kind", None)}')
        assert isinstance(value, Handle) and value.kind == 'object'
    finally:
        asyncio.run(activity.aclose())
        guest.close_all()


def probe_cursor_escape():
    guest = Guest('worker', 'incarnation')
    bound = scope()
    guest.open_scope(bound)
    cyclic = []
    cyclic.append(cyclic)
    handle = guest.encode(bound, iter([cyclic, 'second']))
    outcome = guest.execute(request('method', dict(receiver=handle, path=['__next__'], args=[], kwargs={}), bound))
    second = guest.execute(request('next', dict(receiver=handle, args=[], kwargs={}), bound, 2))
    report('PY-04 raw iterator method', f'first={outcome["status"]}/{outcome["error"]["code"]} second={second["value"]}')
    assert outcome['error']['code'] == 'cyclic_value' and second['value']['value'] == 'second'
    guest.close_all()


def probe_retry_cleanup():
    import grpc
    from snakebridge_channel.server import create_server
    from snakebridge_channel.protocol_pb2 import Frame
    from snakebridge_channel.protocol_pb2_grpc import EndpointStub
    class Cursor:
        def __init__(self):
            self.closes = 0
        def __iter__(self):
            return self
        def __next__(self):
            return 1
        def close(self):
            self.closes += 1
            if self.closes == 1:
                raise RuntimeError('fixture finalizer failed after effect')
    guest = Guest('worker', 'incarnation')
    bound = scope()
    guest.open_scope(bound)
    cursor = Cursor()
    handle = guest.encode(bound, cursor)
    server, service, endpoint = create_server(listen='127.0.0.1:0', worker_id='worker', token='fixture-token', insecure_loopback=True, guest=guest, incarnation_id='incarnation')
    server.start()
    service.start()
    channel = grpc.insecure_channel(endpoint)
    metadata = [('authorization', 'Bearer fixture-token')]
    stub = EndpointStub(channel)
    def frame(body):
        return Frame(protocol=1, body=wire.encode_body(body))
    def hello(client):
        return wire.decode_body(stub.Hello(frame(dict(client_id=client, worker_id='worker', session_ttl_ms=30000, max_frame_bytes=8388608)), metadata=metadata, timeout=2).body)
    try:
        grpc.channel_ready_future(channel).result(timeout=3)
        first = hello('first')
        fence = {key: first[key] for key in ('worker_id','incarnation_id','session_id')}
        body = wire.decode_body(stub.Invoke(frame(dict(fence, request=wire.encode_request(request('close_cursor', dict(receiver=handle, args=[], kwargs={}), bound)))), metadata=metadata, timeout=2).body)
        outcome = wire.decode_outcome(body['outcome'])
        deadline = time.monotonic() + 3
        replacement = None
        while time.monotonic() < deadline:
            try:
                replacement = hello('second')
                break
            except grpc.RpcError as error:
                if error.code() != grpc.StatusCode.RESOURCE_EXHAUSTED:
                    raise
                time.sleep(.01)
        report('PY-02 finalizer replay and re-lease', f'status={outcome["status"]} error={outcome["error"]["code"]} cleanup={outcome["error"]["details"].get("cleanup_status")} close_calls={cursor.closes} replacement={replacement is not None} same_incarnation={bool(replacement and replacement["incarnation_id"] == first["incarnation_id"])}')
        assert outcome['error']['details']['cleanup_status'] == 'failed'
        assert cursor.closes == 2 and replacement and replacement['incarnation_id'] == first['incarnation_id']
    finally:
        channel.close()
        service.stop()
        server.stop(0).wait(timeout=3)


if __name__ == '__main__':
    probe_order()
    probe_asyncgen()
    probe_cursor_escape()
    probe_retry_cleanup()
    print('All four counterexamples reproduced (these assertions describe current defects, not desired behavior).')
