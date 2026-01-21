import math
import time

class SatK3Solver:
    """
    针对 Problem 5.1: Minimize triangles in kK2-saturated graphs.
    Target: sat_{K3}(n, K3, kK2)
    """
    
    def __init__(self):
        pass

    def _nCr(self, n, r):
        """鲁棒的组合数计算"""
        if r < 0 or r > n:
            return 0
        return math.comb(n, r)

    def _get_balanced_odd_partition(self, total_sum, num_parts):
        """
        [核心算法] 将总数 total_sum 分配给 num_parts 个奇数。
        原理：为了最小化凸函数（三角形数量），必须使分支大小尽可能均匀（方差最小）。
        """
        # 1. 物理限制检查
        if num_parts <= 0: return None
        if total_sum < num_parts: return None # 每个人至少分1个，不够分
        if (total_sum % 2) != (num_parts % 2): return None # 奇偶性不符
        
        # 2. 基础分配 (向下取奇)
        # 先求平均值
        base = total_sum // num_parts
        # 如果平均值是偶数，这就尴尬了，基础值必须减1变成奇数
        if base % 2 == 0:
            base -= 1
            
        # 3. 均摊余数
        current_sum = base * num_parts
        remainder = total_sum - current_sum
        
        # 余数必然是偶数 (因为 total 和 current 奇偶性由 num_parts 决定)
        # 将余数以 +2 的形式分配给前 k 个分支
        num_large = remainder // 2
        
        # 构造列表: [大的奇数] * n_large + [小的奇数] * n_small
        # 例如: 分配 10 给 3个奇数 -> base=3, rem=1(不行) -> base=3, rem=1? 
        # 让我们手动推导一下: 10 // 3 = 3. 3*3=9. 余 1. 
        # 等等，10和3奇偶不同，上面校验会拦截。
        # 再例: 分配 11 给 3个奇数 -> base=3. rem=2. -> [5, 3, 3]
        partition = [base + 2] * num_large + [base] * (num_parts - num_large)
        return partition

    def calculate_loss(self, a, d_list):
        """
        计算三角形总数 (Objective Function)
        Formula: C(a,3) + C(a,2)*sum(d) + a*sum(C(d,2)) + sum(C(d,3))
        """
        sum_d = sum(d_list)
        
        # Term 1: 中心内部 (3点都在 a)
        term1 = self._nCr(a, 3)
        
        # Term 2: 2点在中心，1点在分支
        term2 = self._nCr(a, 2) * sum_d
        
        # Term 3: 1点在中心，2点在分支 (关键项，随均分程度变化)
        term3 = a * sum([self._nCr(d, 2) for d in d_list])
        
        # Term 4: 分支内部 (3点都在分支)
        term4 = sum([self._nCr(d, 3) for d in d_list])
        
        return term1 + term2 + term3 + term4

    def solve(self, n, k):
        """
        对给定的 n, k，遍历所有合法的 a，找到最优解。
        """
        best_res = {
            'loss': float('inf'),
            'a': -1, 
            'd_list': [],
            'structure': 'Unknown'
        }
        
        # a 的理论范围是 [0, k-1]。为了绘制完整曲线，我们稍微多搜一点。
        search_range = range(0, k + 2)
        
        for a in search_range:
            # 约束公式: t = n - 2k + 2 + a
            t = n - 2 * k + 2 + a
            
            # 物理可行性检查
            if t <= 0: continue
            
            # 剩余节点分配
            target_sum = n - a
            d_list = self._get_balanced_odd_partition(target_sum, t)
            
            if d_list:
                loss = self.calculate_loss(a, d_list)
                
                # 记录最优
                if loss < best_res['loss']:
                    
                    # 标记结构类型
                    if a == 0: s_type = "Disjoint (a=0)"
                    elif a == 1: s_type = "Join/Star (a=1)"
                    else: s_type = f"Center-{a}"
                    
                    best_res = {
                        'loss': loss,
                        'a': a,
                        'd_list': d_list,
                        'structure': s_type
                    }
        
        return best_res

# --- 实验运行代码 ---

def run_experiment():
    solver = SatK3Solver()
    
    # 设定实验参数：你可以修改这里
    N_list = [20, 50, 100]  # 测试三种不同规模的图
    K_range = range(2, 10)  # k 从 2 扫描到 9
    
    print("=" * 80)
    print("实验目标：寻找最小化三角形的最优结构 (Problem 5.1)")
    print("关注点：观察 'Best_a' 这一列，寻找它从 1 变成 0 的时刻 (相变点)")
    print("=" * 80)

    for n in N_list:
        print(f"\n>>> 正在计算 n = {n} ...")
        print(f"{'k':<4} | {'Best_a':<6} | {'Min_Triangles':<15} | {'Structure':<18} | {'Branches (Sample)'}")
        print("-" * 85)
        
        for k in K_range:
            result = solver.solve(n, k)
            
            # 格式化输出
            d_str = str(result['d_list'])
            if len(d_str) > 30: d_str = d_str[:25] + "...]" # 太长截断
            
            # 高亮关键相变
            highlight = ""
            if k == 2 and result['a'] == 1: highlight = " (Ref: Star Graph)"
            if result['structure'] == "Disjoint (a=0)" and k > 2:
                 # 简单的逻辑判断：如果是 k=3 且变成了 a=0
                 if k == 3: highlight = " <--- PHASE TRANSITION!"
            
            print(f"{k:<4} | {result['a']:<6} | {result['loss']:<15} | {result['structure']:<18} | {d_str}{highlight}")

if __name__ == "__main__":
    start_time = time.time()
    run_experiment()
    print(f"\nTotal Runtime: {time.time() - start_time:.4f}s")