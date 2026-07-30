#include <algorithm>
#include <bitset>
#include <iostream>
#include <string>
#include <tuple>
#include <vector>

using namespace std;
static constexpr int MAX_N = 1000;

struct BMResult {
    int lc;
};

BMResult bm(const vector<unsigned char>& bits) {
    int n = (int)bits.size();
    bitset<MAX_N + 1> c, b;
    c[0] = 1;
    b[0] = 1;
    int lc = 0;
    int m = 1;
    for (int pos = 0; pos < n; ++pos) {
        unsigned char discrepancy = bits[pos];
        for (int j = 1; j <= lc; ++j) {
            discrepancy ^= (unsigned char)(c[j] & bits[pos - j]);
        }
        if (discrepancy) {
            bitset<MAX_N + 1> old_c = c;
            c ^= (b << m);
            if (2 * lc <= pos) {
                lc = pos + 1 - lc;
                b = old_c;
                m = 1;
            } else {
                ++m;
            }
        } else {
            ++m;
        }
    }
    return {lc};
}

int hamming(const vector<unsigned char>& a, const vector<unsigned char>& b) {
    int k = 0;
    for (size_t i = 0; i < a.size(); ++i) k += a[i] != b[i];
    return k;
}

tuple<int, int, int> objective(const vector<unsigned char>& original, const vector<unsigned char>& bits) {
    int k = hamming(original, bits);
    int lc = bm(bits).lc;
    return {k + lc, k, lc};
}

vector<unsigned char> parse_bits(const string& s) {
    vector<unsigned char> bits;
    bits.reserve(s.size());
    for (char ch : s) {
        if (ch == '0' || ch == '1') bits.push_back((unsigned char)(ch - '0'));
    }
    return bits;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string original_text, candidate_text;
    int max_pos = 0;
    int max_flips = 2;
    cin >> max_pos >> max_flips >> original_text >> candidate_text;
    vector<unsigned char> original = parse_bits(original_text);
    vector<unsigned char> best_bits = parse_bits(candidate_text);
    if (original.size() != best_bits.size() || original.empty()) {
        cerr << "invalid input\n";
        return 2;
    }
    max_pos = min(max_pos, (int)original.size());

    auto best = objective(original, best_bits);
    vector<int> best_move;
    cerr << "start " << get<0>(best) << " " << get<1>(best) << " " << get<2>(best) << "\n";

    auto test_move = [&](const vector<int>& move) {
        vector<unsigned char> trial = best_bits;
        for (int pos : move) trial[pos] ^= 1;
        auto obj = objective(original, trial);
        if (obj < best) {
            best = obj;
            best_move = move;
            cout << "FOUND";
            for (int pos : move) cout << " " << pos;
            cout << " OBJ " << get<0>(obj) << " " << get<1>(obj) << " " << get<2>(obj) << "\n";
        }
    };

    if (max_flips >= 1) {
        for (int a = 0; a < max_pos; ++a) test_move({a});
    }
    if (max_flips >= 2) {
        for (int a = 0; a < max_pos; ++a) {
            for (int b = a + 1; b < max_pos; ++b) test_move({a, b});
        }
    }
    if (max_flips >= 3) {
        for (int a = 0; a < max_pos; ++a) {
            for (int b = a + 1; b < max_pos; ++b) {
                for (int c = b + 1; c < max_pos; ++c) test_move({a, b, c});
            }
        }
    }

    cout << "BEST " << get<0>(best) << " " << get<1>(best) << " " << get<2>(best);
    for (int pos : best_move) cout << " " << pos;
    cout << "\n";
    return 0;
}
