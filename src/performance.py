"""Conservative, adaptive local CPU profile."""
import os

def cpu_threads():
    try:
        import psutil
        count = psutil.cpu_count(logical=False) or os.cpu_count() or 4
        # Respect CPU affinity where available.
        try:
            count = min(count, len(psutil.Process().cpu_affinity()))
        except (AttributeError, OSError):
            pass
    except ImportError:
        count = os.cpu_count() or 4
    try:
        return max(1, min(count, int(os.environ.get('MARVOI_CPU_THREADS', count))))
    except ValueError:
        return max(1, count)
