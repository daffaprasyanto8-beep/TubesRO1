from collections import deque


class BreakthroughPDAM:

  def __init__(self, nodes):
    self.nodes = nodes
    self.capacity = {u: {} for u in nodes}
    self.flow = {u: {} for u in nodes}
    self.edges = []

  def add_edge(self, u, v, cap):
    cap_val = float(cap)
    if v not in self.capacity[u]:
      self.edges.append((u, v))
    self.capacity[u][v] = self.capacity[u].get(v, 0.0) + cap_val
    self.flow[u][v] = self.flow[u].get(v, 0.0)

    if u not in self.capacity[v]:
      self.capacity[v][u] = 0.0
    if u not in self.flow[v]:
      self.flow[v][u] = 0.0

  def _forward_slack(self, u, v):
    cap = self.capacity.get(u, {}).get(v, 0.0)
    flw = self.flow.get(u, {}).get(v, 0.0)
    return cap - flw

  def _backward_slack(self, u, v):
    return self.flow.get(v, {}).get(u, 0.0)

  def _labeling_pass(self, source, sink):
    """
        Pelabelan Breakthrough Method:
        labels[v] = (prev_node, delta_flow_to_v, direction)
        """
    labels = {node: None for node in self.nodes}
    order = []

    labels[source] = (None, float("inf"), "SOURCE")
    queue = deque([source])
    order.append(source)

    breakthrough = False

    while queue:
      u = queue.popleft()
      _, u_flow, _ = labels[u]

      # 1. Forward labeling (+)
      for v in self.nodes:
        if labels[v] is None:
          f_slack = self._forward_slack(u, v)
          if f_slack > 1e-9:
            delta = min(u_flow, f_slack)
            labels[v] = (u, delta, "+")
            order.append(v)
            if v == sink:
              breakthrough = True
              break
            queue.append(v)

      if breakthrough:
        break

      # 2. Backward labeling (-)
      for v in self.nodes:
        if labels[v] is None:
          b_slack = self._backward_slack(u, v)
          if b_slack > 1e-9:
            delta = min(u_flow, b_slack)
            labels[v] = (u, delta, "-")
            order.append(v)
            if v == sink:
              breakthrough = True
              break
            queue.append(v)

      if breakthrough:
        break

    path = None
    bottleneck = 0.0
    if breakthrough:
      bottleneck = labels[sink][1]
      rev_path = []
      curr = sink
      while curr is not None:
        rev_path.append(curr)
        curr = labels[curr][0]
      path = list(reversed(rev_path))

    return breakthrough, path, bottleneck, labels, order

  def print_iteration(
      self,
      iteration,
      labels=None,
      order=None,
      path=None,
      bottleneck=0.0,
      total_flow=0.0,
      status="",
  ):
    print("=" * 92)
    if iteration == 0:
      print("KONDISI AWAL (ITERASI 0 - ALIRAN AWAL = 0)")
    else:
      print(f"ITERASI KE-{iteration} | STATUS: {status}")
      if order:
        print("\nUrutan Pelabelan Simpul:")
        for node in order:
          prev_node, val, dir_sign = labels[node]
          if prev_node is None:
            print(f"  - {node:<28}: [ -, inf ] (Source)")
          else:
            arah = "Maju (+)" if dir_sign == "+" else "Mundur (-)"
            print(
                f"  - {node:<28}: [ {prev_node}, {val:.3f} ]  ({arah} dari"
                f" {prev_node})"
            )
      if path:
        print(f"\nJalur Breakthrough : {' -> '.join(path)}")
        print(f"Nilai Breakthrough : {bottleneck:.3f}")

    print(f"\nTotal Flow Saat Ini: {total_flow:.3f}")
    print("-" * 92)
    print(
        f"{'Asal':<28} {'Tujuan':<18} {'Flow':>10} {'Cap':>10}"
        f" {'Res Maju(+)':>11} {'Res Mundur(-)':>13}"
    )
    print("-" * 92)
    for u, v in self.edges:
      cap = self.capacity[u][v]
      flw = max(0.0, self.flow[u][v])
      res_forward = max(0.0, cap - flw)
      res_backward = flw
      print(
          f"{u:<28} {v:<18} {flw:>10.3f} {cap:>10.3f}"
          f" {res_forward:>11.3f} {res_backward:>13.3f}"
      )
    print("=" * 92)

  def solve(self, source, sink, jeda_per_iterasi=True):
    total_flow = 0.0
    iteration = 0

    self.print_iteration(iteration=0, total_flow=total_flow)
    if jeda_per_iterasi:
      input("Tekan ENTER untuk memulai Iterasi ke-1...")

    while True:
      iteration += 1
      breakthrough, path, bottleneck, labels, order = self._labeling_pass(
          source, sink
      )

      if not breakthrough:
        self.print_iteration(
            iteration=iteration,
            labels=labels,
            order=order,
            path=None,
            bottleneck=0.0,
            total_flow=total_flow,
            status="NON-BREAKTHROUGH (Sink tidak tercapai -> Optimal)",
        )
        break

      for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        _, _, dir_sign = labels[v]
        if dir_sign == "+":
          self.flow[u][v] += bottleneck
        else:
          self.flow[v][u] -= bottleneck

      total_flow += bottleneck

      self.print_iteration(
          iteration=iteration,
          labels=labels,
          order=order,
          path=path,
          bottleneck=bottleneck,
          total_flow=total_flow,
          status="BREAKTHROUGH",
      )

      if jeda_per_iterasi:
        input(
            f"Hasil & residual Iterasi ke-{iteration} ditampilkan. Tekan ENTER"
            " untuk lanjut..."
        )

    print(f"\nMAXIMUM FLOW OPTIMAL (BREAKTHROUGH METHOD): {total_flow:.3f}")
    return total_flow


if __name__ == "__main__":
  nodes = [
      "PDAM Surya Sembada Surabaya",
      "Karang Pilang III",
      "Ngagel I",
      "Ngagel II",
      "Zona 2",
      "Zona 1",
      "Zona 3",
      "Sink (T)",
  ]

  net = BreakthroughPDAM(nodes)

  # 1. Source -> Instalasi Pengolahan (sesuai diagram)
  net.add_edge("PDAM Surya Sembada Surabaya", "Karang Pilang III", 156717)
  net.add_edge("PDAM Surya Sembada Surabaya", "Ngagel I", 1508.794)
  net.add_edge("PDAM Surya Sembada Surabaya", "Ngagel II", 0)

  # 2. Instalasi Pengolahan -> Zona (sesuai panah merah, biru, merah muda, dan kapasitas pada gambar)
  # Garis merah dari Karang Pilang III
  net.add_edge("Karang Pilang III", "Zona 2", 0)
  net.add_edge("Karang Pilang III", "Zona 1", 3501.91)
  net.add_edge("Karang Pilang III", "Zona 3", 1875.373)

  # Garis biru dari Ngagel I
  net.add_edge("Ngagel I", "Zona 2", 4230.794)
  net.add_edge("Ngagel I", "Zona 1", 0)
  net.add_edge("Ngagel I", "Zona 3", 0)

  # Garis merah muda dari Ngagel II
  net.add_edge("Ngagel II", "Zona 1", 0)
  net.add_edge("Ngagel II", "Zona 3", 431)

  # 3. Zona -> Sink (T) (sesuai diagram)
  net.add_edge("Zona 2", "Sink (T)", 4230.794)
  net.add_edge("Zona 1", "Sink (T)", 3501.91)
  net.add_edge("Zona 3", "Sink (T)", 2306.373)

  net.solve(
      source="PDAM Surya Sembada Surabaya",
      sink="Sink (T)",
      jeda_per_iterasi=True,
  )
