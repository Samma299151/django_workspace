from functools import wraps
from django.shortcuts import redirect

# ログインしてない場合にログイン画面に飛ぶ
def login_check(view_func):
    # view_func=Viewの関数名が入る
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # ユーザーがURL(View関数の)にアクセスするとwrapper()が実行される
        if "employee_no" not in request.session:
            # セッションにemployee_noの記録があるかを確認(ログインしたか)
            return redirect("Login")
        # ログインされている場合はそのままアクセスしたURLを表示
        return view_func(request, *args, **kwargs)
    return wrapper