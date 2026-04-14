import threading
import time
import os
from multiprocessing import Pool, cpu_count
import os
import time
import asyncio
import time
from datetime import datetime, timezone
from typing import Optional
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import norm
from ipywidgets import interact, FloatSlider
import plotly.graph_objects as go
'''多进程'''

# def long_time_task(i):
#     print('子进程: {} - 任务{}'.format(os.getpid(), i))
#     time.sleep(2)
#     print("结果: {}".format(8 ** 20))
#
# if __name__=='__main__':
#     print('当前母进程: {}'.format(os.getpid()))
#     start = time.time()
#     p1 = Process(target=long_time_task, args=(1,))
#     p2 = Process(target=long_time_task, args=(2,))
#     print('等待所有子进程完成。')
#     p1.start()
#     p2.start()
#     p1.join()
#     p2.join()
#     end = time.time()
#     print("总共用时{}秒".format((end - start)))

# def long_time_task(i):
#     print('子进程: {} - 任务{}'.format(os.getpid(), i))
#     time.sleep(2)
#     print("结果: {}".format(8 ** 20))
#
# if __name__=='__main__':
#     print("CPU内核数:{}".format(cpu_count()))
#     print('当前母进程: {}'.format(os.getpid()))
#     start = time.time()
#     p = Pool(4)
#     for i in range(5):
#         p.apply_async(long_time_task, args=(i,))
#     print('等待所有子进程完成。')
#     p.close()
#     p.join()
#     end = time.time()
#     print("总共用时{}秒".format((end - start)))

'''使用继承类来创建多线程'''

# def long_time_task(i, delay=2):
#     print(f"[{threading.current_thread().name}] PID={os.getpid()} 任务={i} 开始")
#     time.sleep(delay)
#     return 8 ** 20
#
# class MyThread(threading.Thread):
#     def __init__(self, func, args=(), name=None, daemon=False):
#         super().__init__(name=name, daemon=daemon)  # 真正设置线程名/是否守护
#         self.func = func
#         self.args = args
#         self.result = None
#         self.exc = None
#
#     def run(self):
#         try:
#             self.result = self.func(*self.args)     # 支持多个参数
#         except Exception as e:
#             self.exc = e
#
# if __name__ == "__main__":
#     start = time.time()
#     threads = []
#     for i in range(1, 3):
#         t = MyThread(long_time_task, args=(i, 2), name=f"Worker-{i}")
#         t.start()
#         threads.append(t)
#
#     for t in threads:
#         t.join()
#         if t.exc:
#             print(f"{t.name} 异常：{t.exc}")
#         else:
#             print(f"{t.name} 结果：{t.result}")
#
#     print(f"总用时：{round(time.time() - start, 3)}s")

'''多线程的锁'''
#
# class Account:
#     def __init__(self):
#         self.balance = 0
#
#     def add(self, lock):
#         # 获得锁
#         lock.acquire()
#         for i in range(0, 100000):
#             self.balance += 1
#         # 释放锁
#         lock.release()
#
#     def delete(self, lock):
#         # 获得锁
#         lock.acquire()
#         for i in range(0, 100000):
#             self.balance -= 1
#             # 释放锁
#         lock.release()
#
# if __name__ == "__main__":
#     account = Account()
#     lock = threading.Lock()
#     # 创建线程
#     thread_add = threading.Thread(target=account.add, args=(lock,), name='Add')
#     thread_delete = threading.Thread(target=account.delete, args=(lock,), name='Delete')
#
#     # 启动线程
#     thread_add.start()
#     thread_delete.start()
#
#     # 等待线程结束
#     thread_add.join()
#     thread_delete.join()
#
#     print('The final balance is: {}'.format(account.balance))


'''面试题目'''
'''这是一道面试题目, A是个继承类, 然后下面的那个run好像面试官说是个callback函数 第一个on_data_arrive 只针对c1, 它期望c1以每秒变化千分之一的速度收敛至1,
同时如果调用时有新的数据传入,那么新的数据覆盖原来的数据,再收敛至1; 
第二个on_notice_arrive 呢只针对于c2, 但是有start, end的限制: 要在end的那一刻收敛至1, 要在start之后才开始. 收敛的速度倒是没有做限制'''
# class A:
#     def __init__(self, cfg=None):
#         self.c1 = 1.0
#         self.c2 = 1.0
#         self._lock = threading.Lock()
#         self._thread_c1 = None
#         self._thread_c2 = None
#         self._stop_c1 = threading.Event()
#         self._stop_c2 = threading.Event()
#
#     # run只是为了演示（此题中不一定需要）
#     def run(self):
#         print(f"[{datetime.now()}] c1={self.c1:.3f}, c2={self.c2:.3f}")
#
#     # =============== c1：每秒变化0.001收敛到1 ===================
#     def on_data_arrive(self, data: float):
#         """新数据到来时：立即覆盖c1并以每秒0.001的速度收敛到1"""
#         # 停止旧线程
#         if self._thread_c1 and self._thread_c1.is_alive():
#             self._stop_c1.set()
#             self._thread_c1.join()
#
#         with self._lock:
#             self.c1 = float(data)
#             self._stop_c1 = threading.Event()
#
#         # 定义内部工作函数（闭包）
#         def worker():
#             while not self._stop_c1.is_set():
#                 time.sleep(1)   # 每秒执行一次
#                 with self._lock:
#                     if abs(self.c1 - 1.0) < 1e-6:
#                         self.c1 = 1.0
#                         break
#                     # 每秒靠近1，步长0.001
#                     if self.c1 < 1.0:
#                         self.c1 = min(1.0, self.c1 + 0.001)
#                     else:
#                         self.c1 = max(1.0, self.c1 - 0.001)
#
#         # 启动新线程
#         self._thread_c1 = threading.Thread(target=worker, daemon=True)
#         self._thread_c1.start()
#
#     # =============== c2：在[start, end]之间线性到1 ===================
#     def on_notice_arrive(self, notice: float, start: datetime, end: datetime):
#         """在start之后开始，在end时刻恰好到1"""
#         # 停止旧线程
#         if self._thread_c2 and self._thread_c2.is_alive():
#             self._stop_c2.set()
#             self._thread_c2.join()
#
#         with self._lock:
#             self._stop_c2 = threading.Event()
#             self.c2 = float(notice)
#
#         # 计算参数
#         total_time = (end - start).total_seconds()
#         if total_time <= 0:
#             self.c2 = 1.0
#             return
#         rate = (1.0 - notice) / total_time  # 每秒应增加的量
#
#         # 内部闭包函数
#         def worker():
#             now = datetime.now()
#             # 等到start时间再开始
#             if now < start:
#                 time.sleep((start - now).total_seconds())
#
#             t0 = time.time()
#             while not self._stop_c2.is_set():
#                 time.sleep(1)
#                 elapsed = time.time() - t0
#                 with self._lock:
#                     self.c2 = notice + rate * elapsed
#                     if self.c2 >= 1.0 or datetime.now() >= end:
#                         self.c2 = 1.0
#                         break
#
#         # 启动新线程
#         self._thread_c2 = threading.Thread(target=worker, daemon=True)
#         self._thread_c2.start()

'''同面试题目异步实现'''

# class A:
#     def __init__(self, cfg=None):
#         self.c1: float = 1.0
#         self.c2: float = 1.0
#
#         # 协程任务句柄（可取消/覆盖）
#         self._task_c1: Optional[asyncio.Task] = None
#         self._task_c2: Optional[asyncio.Task] = None
#
#         # 保护共享状态
#         self._lock = asyncio.Lock()
#
#     # 可选：用于观测当前值（非必须）
#     async def run(self):
#         async with self._lock:
#             c1, c2 = self.c1, self.c2
#         print(f"[{datetime.now()}] c1={c1:.6f}, c2={c2:.6f}")
#         return c1, c2
#
#     # ================== c1：每秒变化 0.001 收敛到 1 ==================
#     async def on_data_arrive(self, data: float):
#         """
#         新数据到来：
#         1) 立刻覆盖 c1 = data
#         2) 启动/重启后台协程，以“每秒 0.001”的固定步长向 1 线性靠拢
#         """
#         # 取消旧任务（如果存在）
#         if self._task_c1 and not self._task_c1.done():
#             self._task_c1.cancel()
#             try:
#                 await self._task_c1
#             except asyncio.CancelledError:
#                 pass
#
#         # 覆盖 c1
#         async with self._lock:
#             self.c1 = float(data)
#
#         # 内嵌 worker 协程（只在本函数里定义）
#         async def _worker_c1():
#             STEP_PER_SEC = 0.001
#             t_prev = time.monotonic()
#             try:
#                 while True:
#                     await asyncio.sleep(0.05)  # 细颗粒度，保证可取消且更平滑
#                     t_now = time.monotonic()
#                     dt = t_now - t_prev
#                     t_prev = t_now
#
#                     step = STEP_PER_SEC * dt  # 用真实经过时间计算步长
#                     async with self._lock:
#                         if abs(self.c1 - 1.0) <= 1e-9:
#                             self.c1 = 1.0
#                             return
#                         if self.c1 < 1.0:
#                             self.c1 = min(1.0, self.c1 + step)
#                         else:
#                             self.c1 = max(1.0, self.c1 - step)
#             except asyncio.CancelledError:
#                 # 被新数据覆盖：正常退出
#                 return
#
#         # 启动新任务
#         self._task_c1 = asyncio.create_task(_worker_c1())
#
#     # ========== c2：start 之后开始；end 时刻线性到 1（速度恒定） ==========
#     async def on_notice_arrive(self, notice: float, start: datetime, end: datetime):
#         """
#         收到 (notice, start, end)：
#         - 只在 start 之后开始；
#         - 以恒定速度线性推进，在 end 时刻严格等于 1；
#         - 新计划会取消旧计划。
#         """
#         if end <= start:
#             raise ValueError("end 必须晚于 start")
#
#         # 取消旧任务（如果存在）
#         if self._task_c2 and not self._task_c2.done():
#             self._task_c2.cancel()
#             try:
#                 await self._task_c2
#             except asyncio.CancelledError:
#                 pass
#
#         # 统一为带时区的 UTC 时间戳，避免时区/夏令时问题
#         def ts_utc(dt: datetime) -> float:
#             if dt.tzinfo is None:
#                 dt = dt.replace(tzinfo=timezone.utc)
#             else:
#                 dt = dt.astimezone(timezone.utc)
#             return dt.timestamp()
#
#         start_ts = ts_utc(start)
#         end_ts   = ts_utc(end)
#         total = end_ts - start_ts
#         if total <= 0:
#             async with self._lock:
#                 self.c2 = 1.0
#             return
#
#         # 进入计划前先把 c2 设置为 notice（最新为准）
#         async with self._lock:
#             self.c2 = float(notice)
#
#         # 内嵌 worker 协程
#         async def _worker_c2():
#             rate = (1.0 - notice) / total  # 每秒增加量（恒定速度）
#             try:
#                 # 若当前未到 start，先等待到 start
#                 now_wall = time.time()
#                 if now_wall < start_ts:
#                     await asyncio.sleep(start_ts - now_wall)
#
#                 # 线性推进：从 notice 走到 1
#                 t_prev = time.monotonic()
#                 while True:
#                     await asyncio.sleep(0.05)
#                     t_now = time.monotonic()
#                     dt = t_now - t_prev
#                     t_prev = t_now
#
#                     now_wall = time.time()
#                     # 临界：快到 end 时做精确对齐
#                     if now_wall >= end_ts:
#                         async with self._lock:
#                             self.c2 = 1.0
#                         return
#
#                     inc = rate * dt
#                     async with self._lock:
#                         self.c2 += inc
#                         # 保护：若数值或时间都很接近终点，最后一次对齐到 1
#                         if (end_ts - now_wall) <= 0.06 or abs(1.0 - self.c2) <= 5e-4:
#                             remain = max(0.0, end_ts - time.time())
#                             if remain > 0:
#                                 await asyncio.sleep(remain)
#                             self.c2 = 1.0
#                             return
#             except asyncio.CancelledError:
#                 # 被新计划覆盖：正常退出
#                 return
#
#         # 启动新任务
#         self._task_c2 = asyncio.create_task(_worker_c2())


'''sabr微笑曲线html版'''
#
# def sabr_iv(alpha, beta, rho, nu, F, K, T):
#     if F == K:
#         term1 = alpha / (F ** (1 - beta))
#         term2 = 1 + (((1 - beta)**2 / 24)*(alpha**2 / (F**(2-2*beta))) +
#                      (rho * beta * nu * alpha)/(4 * F**(1-beta)) +
#                      ((2 - 3*rho**2) * nu**2 / 24))*T
#         return term1 * term2
#
#     FK = F*K
#     logFK = np.log(F/K)
#     z = (nu/alpha) * (FK**((1-beta)/2)) * logFK
#     x = np.log((np.sqrt(1 - 2*rho*z + z*z) + z - rho)/(1 - rho))
#
#     term1 = alpha / (FK**((1-beta)/2))
#     term2 = z / x
#     term3 = 1 + (((1-beta)**2/24)*(alpha**2/(FK**(1-beta))) +
#                  (rho * beta * nu * alpha)/(4 * FK**((1-beta)/2)) +
#                  ((2 - 3*rho**2)*nu**2/24))*T
#
#     return term1 * term2 * term3
#
# def sabr_smile(alpha, beta, rho, nu, T, F=100):
#     strikes = np.linspace(60, 140, 200)
#     vol = [sabr_iv(alpha, beta, rho, nu, F, k, T) for k in strikes]
#     return strikes, vol
#
# params = dict(alpha=0.2, beta=0.7, rho=-0.3, nu=0.5, T=0.5)
# strikes, vol = sabr_smile(**params)
#
# fig = go.Figure()
# fig.add_trace(go.Scatter(x=strikes, y=vol, mode="lines"))
#
# fig.update_layout(
#     title="SABR Volatility Smile — Clean Layout",
#     xaxis_title="Strike",
#     yaxis_title="Implied Vol",
#     width=950,
#     height=900,
#     margin=dict(t=100, l=70, r=40, b=350),
# )
#
# # --------------------------------------------------
# # 每条 slider 单独一行，避免重叠
# # --------------------------------------------------
#
# def make_slider(name, values, y):
#     steps = []
#     for v in values:
#         p2 = params.copy()
#         p2[name] = v
#         xs, ys = sabr_smile(**p2)
#
#         steps.append(dict(
#             method="update",
#             args=[{"x": [xs], "y": [ys]},
#                   {"title": f"SABR Smile — {name} = {v:.2f}"}],
#             label=f"{v:.2f}"
#         ))
#
#     return dict(
#         active=0,
#         currentvalue={"prefix": f"{name}: "},
#         steps=steps,
#         x=0.1,
#         y=y,
#         len=0.8
#     )
#
#
# fig.update_layout(sliders=[
#     make_slider("alpha", np.linspace(0.05, 1, 20), -0.20),
#     make_slider("beta",  np.linspace(0, 1, 20),    -0.40),
#     make_slider("rho",   np.linspace(-0.95, 0.95, 20), -0.60),
#     make_slider("nu",    np.linspace(0.05, 1.5, 20), -0.80),
#     make_slider("T",     np.linspace(0.05, 2, 20), -1.0),
# ])
#
# fig.write_html("sabr_fixed_layout.html")
# print("Saved: sabr_fixed_layout.html")


