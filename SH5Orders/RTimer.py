from threading import Timer
import asyncio


class RepeatedTimer(object):
    def __init__(self, interval, function, loop=None, *args, **kwargs):
        self._timer = None
        self.interval = interval
        self.function = function
        self.args = args
        self.kwargs = kwargs
        self.is_running = False
        self.loop = loop
        self.start()

    def _run(self):
        self.is_running = False
        try:
            if self.loop:
                asyncio.run_coroutine_threadsafe(self.function(*self.args, **self.kwargs), self.loop)
            else:
                self.function(*self.args, **self.kwargs)
        except Exception as e:
            raise e
        self.start()

    def start(self):
        if not self.is_running:
            self._timer = Timer(self.interval, self._run)
            self._timer.start()
            self.is_running = True

    def stop(self):
        self._timer.cancel()
        self.is_running = False
