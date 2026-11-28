ExUnit.start()

defmodule SnakeArchitecture.ConsumerTest do
  use ExUnit.Case, async: false

  test "both installed products own disjoint modules and retain application identities" do
    assert {:ok, _} = Application.ensure_all_started(:snakebridge)
    assert {:ok, pit} = :application.get_key(:snakepit, :modules)
    assert {:ok, bridge} = :application.get_key(:snakebridge, :modules)
    assert MapSet.size(MapSet.intersection(MapSet.new(pit), MapSet.new(bridge))) == 0
    assert Snakepit.Contract in pit
    assert SnakeBridge in bridge
    assert Application.spec(:snakepit, :mod) == []
    assert Application.spec(:snakebridge, :mod) == []
    assert Code.ensure_loaded?(SnakeBridge.Compiler)
  end

  test "the consumer supervises one runtime while Bridge remains stateless" do
    start_supervised!({Snakepit.Runtime, registry: __MODULE__.Registry,
                      authority: "detached-consumer", pools: ["one"]})
    server = Snakepit.Runtime.pool(__MODULE__.Registry, "one")
    assert {:ok, scope} = Snakepit.open_scope(server)
    context = SnakeBridge.Context.new(server, 1_000, scope)
    result = SnakeBridge.call(context, "operator", "add", [20, 22], %{})
    assert result.status == :rejected
    assert result.error.code == :not_implemented
    assert :ok = Snakepit.close_scope(server, scope)
  end

  test "installed priv trees contain the canonical SDK and its dependent guest" do
    pit = :code.priv_dir(:snakepit) |> List.to_string()
    bridge = :code.priv_dir(:snakebridge) |> List.to_string()
    sdk = Path.join(pit, "python")
    guest = Path.join(bridge, "snakebridge/python")
    assert File.regular?(Path.join(sdk, "snakepit_guest/__init__.py"))
    assert File.regular?(Path.join(guest, "snakebridge_guest/adapter.py"))
    assert File.regular?(Path.join(pit, "proto/snakepit_v1.proto"))
    {_, status} = System.cmd("python3", ["-B", "-c",
      "from snakepit_guest import Route; from snakebridge_guest.adapter import Guest; assert Guest(Route('a','p','e','s','g')).capacity > 0"],
      env: [{"PYTHONPATH", sdk <> ":" <> guest}, {"PYTHONDONTWRITEBYTECODE", "1"}])
    assert status == 0
  end
end
