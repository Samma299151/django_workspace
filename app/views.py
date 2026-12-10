from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db import transaction
from django.views.decorators.http import require_POST
from .models import Customer, Employee, CustomerNumbering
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
    # 登録失敗/成功用のメッセージ
    error_message = request.session.pop("regist_error", "")
    success_message = request.session.pop("regist_success", "")

    # 登録フォームからの値を取得する
    if request.method == "POST":
        get_customer_name = request.POST.get("customer_name")
        get_customer_telno = request.POST.get("customer_telno")
        get_customer_postalcode = request.POST.get("customer_postalcode")
        get_customer_address = request.POST.get("customer_address")

        try:
            # トランザクション開始(開始～終了までエラーなどが発生しなかった場合のみ処理を通す＝失敗したらなかったことにする)
            with transaction.atomic():
                # 採番テーブルから値を取得(15)
                numbering = CustomerNumbering.objects.select_for_update().first()

                # 現在の番号に+1する
                current_code = numbering.customer_code
                next_num = int(current_code) + 1
                next_code = str(next_num) # 採番テーブル更新用

                # 採番テーブルアップデート
                CustomerNumbering.objects.filter(customer_code=current_code).update(
                    customer_code = next_code
                )

                # 得意先コードの形式に直す
                new_customer_code = f"RA{next_num:04d}"

                # 得意先テーブルに登録する
                customer = Customer(
                    customer_code = new_customer_code,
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

        except Exception as e:
            request.session["regist_error"] = (
                "登録できませんでした。"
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
    # 検索フォーム(POST) 検索結果をURLに入れてリダイレクトする
    if request.method == "POST":
        get_customer_code = request.POST.get('customer_code')
        return redirect(f'/app/CustomerDelete?customer_code={get_customer_code}')
    
    char = request.GET.get('customer_code')
    data = []
    message = request.session.pop("delete_search_error", "")

    if char:
        data = Customer.objects.filter(
            customer_code = char
        )
        if not data.exists():
            request.session['delete_search_error'] = (
                "該当する得意先は見つかりませんでした。"
            )
            return redirect(f'/app/CustomerDelete?customer_code=')
        
    params = {
        'mainTitle':"管理システム",
        'title':"削除検索",
        'form':CustomerSearchForm(),
        'data':data,
        'message':message,
    }
    return render(request, 'app/CustomerDelete.html', params)

#得意先削除結果(削除処理)
@login_check
def CustomerDeleteResult(request, customer_code):
    # GETで直接URLにアクセスしたらリダイレクトする
    if request.method != "POST":
        return redirect('CustomerDelete')

    # 登録失敗/成功用のメッセージ
    error_message = request.session.pop("customer_delete_error", "")
    success_message = request.session.pop("customer_delete_success", "")

    # get_object_or_404 で安全にCustomerテーブルのcustomer_codeが一致する,delete_flag=0のデータを取り出す
    target = get_object_or_404(Customer, customer_code = customer_code, delete_flag=0)

    # 
    target.customer_name = None
    target.customer_telno = None
    target.customer_postalcode = None
    target.customer_address = None
    target.delete_flag = 1
    target.save()


    params = {
        'mainTitle':'管理システム',
        'title':'削除結果',
        'customer_code':customer_code,
    }
    return render(request, 'app/CustomerDeleteResult.html', params)

# 得意先更新
@login_check
def CustomerUpdate(request):
    # 検索フォーム(POST) 検索結果をURLに入れてリダイレクトする
    if request.method == "POST":
        get_customer_code = request.POST.get('customer_code')
        return redirect(f'/app/CustomerUpdate?customer_code={get_customer_code}')
    
    char = request.GET.get('customer_code')
    data = []
    message = request.session.pop("update_search_error", "")

    if char:
        data = Customer.objects.filter(
            customer_code = char
        )
        if not data.exists():
            request.session['update_search_error'] = (
                "該当する得意先は存在しません。"
            )
            return redirect(f'/app/CustomerUpdate?customer_code=')
        
    params = {
        'mainTitle':"管理システム",
        'title':"更新検索",
        'form':CustomerSearchForm(),
        'data':data,
        'message':message,
    }
    return render(request, 'app/CustomerUpdate.html', params)

@login_check
def CustomerUpdateResult(request, customer_code):
    # GETで直接URLにアクセスしたらリダイレクトする
    if request.method != "POST":
        return redirect('CustomerUpdate')

    # get_object_or_404 で安全にCustomerテーブルのcustomer_codeが一致する,delete_flag=0のデータを取り出す
    target = get_object_or_404(Customer, customer_code = customer_code, delete_flag=0)

    # 更新をかける
    target.customer_name = request.POST.get("customer_name")
    target.customer_telno = request.POST.get("customer_telno")
    target.customer_postalcode = request.POST.get("customer_postalcode")
    target.customer_address = request.POST.get("customer_address")
    target.save()


    params = {
        'mainTitle':'管理システム',
        'title':'更新結果',
        'customer_code':customer_code,
        'data':target,
    }
    return render(request, 'app/CustomerUpdateResult.html', params)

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