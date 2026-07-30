#include <algorithm>
#include <bitset>
#include <iostream>
#include <string>
#include <tuple>
#include <vector>

using namespace std;
static constexpr int N = 1000;

struct State {
    int k = 0;
    int lc = 0;
    int m = 1;
    bitset<N + 1> c;
    bitset<N + 1> b;
    bitset<N> bits;
};

vector<unsigned char> parse_bits(const string& s) {
    vector<unsigned char> bits;
    bits.reserve(s.size());
    for (char ch : s) {
        if (ch == '0' || ch == '1') bits.push_back((unsigned char)(ch - '0'));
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

bool step_state(const State& st, int pos, int bit, int flip_cost, int cap, State& out) {
    unsigned char d = (unsigned char)bit;
    for (int j = 1; j <= st.lc; ++j) d ^= (unsigned char)(st.c[j] & st.bits[pos - j]);
    out = st;
    out.k += flip_cost;
    out.bits[pos] = bit;
    if (!d) {
        ++out.m;
        return true;
    }
    auto old = out.c;
    out.c ^= (out.b << out.m);
    if (2 * out.lc <= pos) {
        int new_lc = pos + 1 - out.lc;
        if (new_lc > cap) return false;
        out.lc = new_lc;
        out.b = old;
        out.m = 1;
    } else {
        ++out.m;
    }
    return true;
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
    int cap, best_score, width;
    string original_text;
    cin >> cap >> best_score >> width >> original_text;
    auto original = parse_bits(original_text);
    if ((int)original.size() != N) return 2;
    State init;
    init.c[0] = 1;
    init.b[0] = 1;
    vector<State> beam{init};
    State best_state;
    bool has_best = false;
    int best_obj = best_score;
    for (int pos = 0; pos < N; ++pos) {
        vector<State> next;
        next.reserve(beam.size() * 2);
        for (const auto& st : beam) {
            for (int flip = 0; flip <= 1; ++flip) {
                int bit = original[pos] ^ flip;
                State ns;
                if (!step_state(st, pos, bit, flip, cap, ns)) continue;
                if (ns.k + ns.lc >= best_score) continue;
                next.push_back(std::move(ns));
            }
        }
        if (next.empty()) {
            cout << "NONE\n";
            return 0;
        }
        sort(next.begin(), next.end(), [](const State& a, const State& b) {
            return tuple<int, int, int, int>(a.k + a.lc, a.k, a.lc, a.m)
                 < tuple<int, int, int, int>(b.k + b.lc, b.k, b.lc, b.m);
        });
        if ((int)next.size() > width) next.resize(width);
        beam.swap(next);
    }
    for (const auto& st : beam) {
        int lc = bm_lc(st.bits);
        int obj = st.k + lc;
        if (obj < best_obj) {
            best_obj = obj;
            best_state = st;
            has_best = true;
            cerr << "best " << obj << " " << st.k << " " << lc << "\n";
        }
    }
    if (!has_best) {
        cout << "NONE\n";
        return 0;
    }
    int lc = bm_lc(best_state.bits);
    cout << "FOUND " << best_obj << " " << best_state.k << " " << lc << " " << bits_string(best_state.bits) << "\n";
    return 0;
}
