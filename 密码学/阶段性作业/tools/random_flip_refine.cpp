#include <algorithm>
#include <bitset>
#include <iostream>
#include <random>
#include <string>
#include <tuple>
#include <vector>

using namespace std;
static constexpr int N = 1000;

vector<unsigned char> parse_bits(const string& s) {
    vector<unsigned char> bits;
    bits.reserve(s.size());
    for (char ch : s) if (ch == '0' || ch == '1') bits.push_back((unsigned char)(ch - '0'));
    return bits;
}

bitset<N> parse_mask(const string& s) {
    bitset<N> bits;
    int i = 0;
    for (char ch : s) {
        if ((ch == '0' || ch == '1') && i < N) bits[i++] = (ch == '1');
    }
    return bits;
}

int bm_lc(const bitset<N>& bits) {
    bitset<N + 1> c, b;
    c[0] = 1;
    b[0] = 1;
    int lc = 0, m = 1;
    for (int pos = 0; pos < N; ++pos) {
        unsigned char d = bits[pos];
        for (int j = 1; j <= lc; ++j) d ^= (unsigned char)(c[j] & bits[pos - j]);
        if (d) {
            auto old = c;
            c ^= (b << m);
            if (2 * lc <= pos) {
                lc = pos + 1 - lc;
                b = old;
                m = 1;
            } else {
                ++m;
            }
        } else {
            ++m;
        }
    }
    return lc;
}

int distance_to_original(const bitset<N>& original, const bitset<N>& bits) {
    return (int)(original ^ bits).count();
}

tuple<int, int, int> objective(const bitset<N>& original, const bitset<N>& bits) {
    int k = distance_to_original(original, bits);
    int lc = bm_lc(bits);
    return {k + lc, k, lc};
}

string bits_string(const bitset<N>& bits) {
    string s;
    s.reserve(N);
    for (int i = 0; i < N; ++i) s.push_back(bits[i] ? '1' : '0');
    return s;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int iterations, max_flip, seed;
    string original_text, candidate_text;
    cin >> iterations >> max_flip >> seed >> original_text >> candidate_text;
    bitset<N> original = parse_mask(original_text);
    bitset<N> cur = parse_mask(candidate_text);
    auto best = objective(original, cur);
    bitset<N> best_bits = cur;
    mt19937 rng(seed);
    uniform_int_distribution<int> pos_dist(0, N - 1);
    uniform_int_distribution<int> count_dist(1, max_flip);
    auto cur_obj = best;
    cerr << "start " << get<0>(best) << " " << get<1>(best) << " " << get<2>(best) << "\n";
    for (int it = 1; it <= iterations; ++it) {
        bitset<N> trial = cur;
        int count = count_dist(rng);
        for (int j = 0; j < count; ++j) trial.flip(pos_dist(rng));
        auto obj = objective(original, trial);
        int delta = get<0>(obj) - get<0>(cur_obj);
        double temperature = max(0.25, 8.0 * (1.0 - (double)it / max(1, iterations)));
        bool accept = delta <= 0;
        if (!accept) {
            double threshold = exp(-(double)delta / temperature);
            accept = uniform_real_distribution<double>(0.0, 1.0)(rng) < threshold;
        }
        if (accept) {
            cur = trial;
            cur_obj = obj;
            if (obj < best) {
                best = obj;
                best_bits = trial;
                cout << "FOUND " << it << " " << get<0>(best) << " " << get<1>(best) << " " << get<2>(best) << "\n";
            }
        }
    }
    cout << "BEST " << get<0>(best) << " " << get<1>(best) << " " << get<2>(best) << " " << bits_string(best_bits) << "\n";
    return 0;
}
