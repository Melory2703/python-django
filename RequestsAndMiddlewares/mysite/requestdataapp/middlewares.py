import time
from django.http import HttpRequest, HttpResponse


last_request = {}


def throttling_middleware(get_response):
    time_limit = 10

    def middleware(request: HttpRequest):
        print("before get response")
        ip = request.META.get("REMOTE_ADDR", "unknown")
        now = time.time()
        last_time = last_request.get(ip, 0)

        if now - last_time < time_limit:
            waiting = int(time_limit - (now - last_time))
            return HttpResponse(f"Rate limit! Waiting: {waiting} seconds", status=429)

        last_request[ip] = now
        response = get_response(request)
        print("after get response")

        return response

    return middleware



# def set_useragent_on_request_middleware(get_response):
#
#     print("initial call")
#     def middleware(request: HttpRequest):
#         print("before get response")
#         request.user_agent = request.META["HTTP_USER_AGENT"]
#         response = get_response(request)
#         print("after get response")
#         return response
#
#     return middleware
#
#
# class CountRequestMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response
#         self.requests_count = 0
#         self.responses_count = 0
#         self.exceptions_count = 0
#
#     def __call__(self, request: HttpRequest):
#         self.requests_count += 1
#         print("requests count", self.requests_count)
#         response = self.get_response(request)
#         self.responses_count += 1
#         print("responses count", self.responses_count)
#         return response
#
#     def process_exception(self, request: HttpRequest, exception: Exception):
#         self.exceptions_count += 1
#         print("got", self.exceptions_count, "exceptions so far")
