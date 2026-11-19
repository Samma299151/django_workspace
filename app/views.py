from django.shortcuts import render,redirect
from django.http import HttpResponse
from .models import Customer, Employee
from .forms import CustomerSearchForm, CustomerRegistForm, UserLoginForm
from .decorators import login_check

# Create your views here.
# 初期画面
def Index(request):
    params = {
        'mainTitle':'管理システム',
        'title':'トップページ',
    }
    return render(request, 'app/Index.html', params)

# 管理メニュー
@login_check
def MainMenu(request):
    params = {
        'mainTitle':'管理システム',
        'title':'管理メニュー',
    }
    return render(request, 'app/MainMenu.html', params)

# 得意先管理メニュー
@login_check
def CustomerManagementMenu(request):
    params = {
        'mainTitle':'管理システム',
        'title':'得意先管理メニュー',
    }
    return render(request, 'app/CustomerManagementMenu.html', params)

# 得意先一覧
@login_check
def CustomerList(request):
    data = Customer.objects.all()
    params = {
        'mainTitle':'管理システム',
        'title':'得意先一覧',
        'data': data,
    }
    return render(request, 'app/CustomerList.html', params)

# 得意先検索
@login_check
def CustomerSearch(request):
    # 検索フォーム(POST)　検索結果をURLに入れてリダイレクトする
    if request.method == "POST":
        get_customer_code = request.POST.get('customer_code')
        return redirect(f'/app/CustomerSearch?customer_code={get_customer_code}')
    
    char = request.GET.get('customer_code') #customer_codeをGETで取得
    data = [] #DBデータの取得場所
    message = request.session.pop("search_error", "") #取得データがないときの

    # 一致するcustomer_codeがあれば表示する、なければメッセージを表示
    if char:
        data = Customer.objects.filter(
            customer_code = char
        )
        if not data.exists():
            request.session["search_error"] = (
                "該当する得意先コードは存在しません。"
            )
            return redirect(f'/app/CustomerSearch?customer_code=')

    params = {
        'mainTitle':'管理システム',
        'title':'得意先検索',
        'form': CustomerSearchForm(),
        'data': data,
        'message':message,
    }

    return render(request, 'app/CustomerSearch.html', params)

# 得意先登録
@login_check
def CustomerRegist(request):
    error_message = request.session.pop("regist_error", "")
    success_message = request.session.pop("regist_success", "")

    # 登録フォームからの値を取得する
    if request.method == "POST":
        get_customer_code = request.POST.get("customer_code")
        get_customer_name = request.POST.get("customer_name")
        get_customer_telno = request.POST.get("customer_telno")
        get_customer_postalcode = request.POST.get("customer_postalcode")
        get_customer_address = request.POST.get("customer_address")

        # 取得した得意先コードがDBにあればエラー
        if Customer.objects.filter(customer_code = get_customer_code).exists():
            request.session["regist_error"] = (
                "登録できませんでした。"
            )
            return redirect("CustomerRegist")
        
        # 取得した値を登録する
        customer = Customer(
            customer_code = get_customer_code,
            customer_name = get_customer_name,
            customer_telno = get_customer_telno,
            customer_postalcode = get_customer_postalcode,
            customer_address = get_customer_address,
            discount_rate = 0,
            delete_flag = 0
        )
        customer.save()
        request.session["regist_success"] = (
            "登録が完了しました。"
        )
        return redirect("CustomerRegist")

    params = {
        'mainTitle':'管理システム',
        'title':'得意先登録',
        'form': CustomerRegistForm(),
        'error_message':error_message,
        'success_message':success_message,
    }
    return render(request, 'app/CustomerRegist.html', params)

# 得意先削除
@login_check
def CustomerDelete(request):
    return HttpResponse("得意先削除")

# 得意先更新
@login_check
def CustomerUpdate(request):
    return HttpResponse("得意先更新")

# ログイン
def Login(request):
    # 初期化
    message = request.session.pop("login_error", "")

    # ログインフォーム(GETで値を受け取る)
    if request.method == "POST":
        get_employee_no = request.POST.get("employee_no")
        get_password = request.POST.get("password")
        
        # 取得した値がDBに存在するものと照合
        employee = Employee.objects.filter(
            employee_no = get_employee_no,
            password = get_password
        )

        # DBのemployee情報と同じor違うなら
        if employee.exists():
            request.session["employee_no"] = get_employee_no
            return redirect("MainMenu")
        else:
            request.session["login_error"] = (
                "IDまたはパスワードが違います。"
            )
            return redirect("Login")

    params = {
        'mainTitle':'管理システム',
        'title':'ログイン',
        'form': UserLoginForm(),
        'message':message,
    }
    return render(request, 'app/Login.html', params)

# 仮実装ログアウト(セッション情報削除→ログイン画面にリダイレクト)
@login_check
def Logout(request):
    request.session.flush()
    return redirect("Login")