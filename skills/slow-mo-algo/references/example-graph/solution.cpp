#include <iostream>
using namespace std;

const int INF = 1000000000;
int g[1010][1010];
int dist[1010];
int done[1010];
int n, m;

int main() {
  cin >> n >> m;
  for (int i = 1; i <= m; i++) {
    int u, v, w;
    cin >> u >> v >> w;
    g[u][v] = w;
    g[v][u] = w;
  }
  for (int i = 1; i <= n; i++) {
    dist[i] = INF;
  }
  dist[1] = 0;
  for (int k = 1; k <= n; k++) {
    int u = 0;
    for (int i = 1; i <= n; i++) {
      if (done[i] == 0 && dist[i] < INF) {
        if (u == 0 || dist[i] < dist[u]) {
          u = i;
        }
      }
    }
    if (u == 0) {
      break;
    }
    done[u] = 1;
    for (int v = 1; v <= n; v++) {
      if (g[u][v] > 0 && done[v] == 0 && dist[u] + g[u][v] < dist[v]) {
        dist[v] = dist[u] + g[u][v];
      }
    }
  }
  for (int i = 1; i <= n; i++) {
    if (dist[i] == INF) {
      cout << -1 << " ";
    } else {
      cout << dist[i] << " ";
    }
  }
  cout << endl;
  return 0;
}
