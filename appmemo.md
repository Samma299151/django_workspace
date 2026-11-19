# アプリケーション作成
python manage.py startapp app

## URL初期設定
1. 作成したアプリケーションに「urls.py」を追加
1. 作成したurls.pyにインポートなどを記述
```Python
from django.urls import path
urlpatterns = []
```
1. cconfig/urls.pyに移動し、内容を変更
```python
from django.contrib import admin
from django.urls import path,include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('app/', include('app.urls')),
]

```
## HTMl初期設定
app配下に「templates」フォルダを作成し、その中に「app」フォルダを作成

## setting.py設定
appを追加する
```python
INSTALLED_APPS = [
...
'app',]
```


# 検索機能追加

## URL設定と画面表示
1. app/urls.pyに下記内容を追加
```python
urlpatterns =[
    path('CustomerManagementMenu', views.CustomerManagementMenu, name='CustomerManagementMenu'),
    path('CustomerSearch', views.CustomerSearch, name='CustomerSearch'),
]
```

1. app/views.pyに内容を追加(画面が表示されるかの確認)
```python
from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.
# 得意先管理メニュー
def CustomerManagementMenu(request):
    return HttpResponse("得意先管理メニュー")

# 得意先検索
def CustomerSearch(request):
    return HttpResponse("得意先検索メニュー")
```

1. サーバーを動かし、該当URLで画面が表示されるかを確認する

## 得意先管理メニュー⇔得意先検索の遷移を追加する

### HTMLを使用しての画面表示P70
1. HTMLを作成する
1. app/templates/app配下にそれぞれのHTMLを作成する
1. h1タグで適当な文字を入力する
1. app/views.pyで関数の中身を書き換える
```python
def CustomerManagementMenu(request):
    return render(request, 'app/CustomerManagementMenu.html')
```
1. 画面が表示されているかを確認する

### ボタンを追加して画面遷移を行うP75
1. HTMLを修正する→{{title}}などに書き換えを行う
1. onclickでURLを追加
url名を使用することでURLの変更に対応
```html
    <button onclick="location.href='{% url 'CustomerManagementMenu' %}'">
        得意先管理メニュー
    </button>
```
エラーが出るけど遷移できているので問題ない

1. app/views.pyの関数を修正する
```python
def CustomerManagementMenu(request):
    params = {
        'title':'得意先管理メニュー',
    }
    return render(request, 'app/CustomerManagementMenu.html', params)

```

## DBからデータを全件取得する(P138~141参照)

### モデルを作成する
1. models.pyを作成する
1. Customerモデルを作成
**設計書の型、桁数に従って作成すること**
```python
class Customer(models.Model):
    customer_code = models.CharField(
        max_length=6,
        primary_key=True)
    customer_name = models.CharField(max_length=20)
    customer_telno = models.CharField(max_length=13)
    customer_postalcode = models.CharField(max_length=8)
    customer_address = models.CharField(max_length=40)
    class Meta:
        db_table = 'customer'
```

### views.pyを書き換えて全件取得する
```python
def CustomerSearch(request):
    data = Customer.objects.all()
    params = {
        'mainTitle':'管理システム',
        'title':'得意先検索',
        'data': data,
    }
    return render(request, 'app/CustomerList.html', params)
```

### HTMlを修正する
for items in data でdata=DBの値を表示する
```html
    <table class="customer-list">
        <tr>
            <th>得意先コード</th>
            <th>得意先名</th>
            <th>電話番号</th>
            <th>郵便番号</th>
            <th>住所</th>
        </tr>
        {% for item in data %}
        <tr>
            <td>{{item.customer_code}}</td>
            <td>{{item.customer_name}}</td>
            <td>{{item.customer_telno}}</td>
            <td>{{item.customer_postalcode}}</td>
            <td>{{item.customer_address}}</td>
        </tr>
        {% endfor %}
    </table>
```

## DBから該当データのみ取得する
**PRG(POST>REDIRECT>GET)を意識する**

### 検索用フォームを作成する
1. form.pyを作成
```python
from django import forms
# 得意先検索用フォーム
class CustomerSearchForm(forms.Form):
    customer_code = forms.CharField(max_length=6, label='得意先コード')
```


### Viewを書き換える
**フォームからの値受け渡し**
```python
    from .forms import CustomerSearchForm
    # 検索フォーム(POST)　検索結果をURLに入れてリダイレクトする
    if request.method == "POST":
        customer_code = request.POST.get('customer_code')
        return redirect(f'/app/CustomerSearch?customer_code={customer_code}')
```
1. フォームを使用できるようにインポートを行う
1. リクエストがPOSTで送信されたかを確認
1. フォームで送られた値(customer_code)を取得
1. 値をURL経由でリダイレクトする

---

**検索機能**
```python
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
```
1. char=フォームの値、data=DBの値、message=エラーメッセージ用セッション
1. charに値があれば、データベース検索を行う(DBのcustomer_code=charのもの)
1. 該当するDBデータがない場合、search_errorとしてセッションにメッセージを残し検索画面に戻す
**⚠リダイレクトを行った際にエラーメッセージが消えないようにセッションを利用**


### HTML書き換え
**検索フォーム**
```html
<div class="search-area">
    <form action="{% url 'CustomerSearch' %}" method="post">
        {% csrf_token %}
        <table>
            <tr>
                {{form.as_table}}
                <td></td>
                <td><button type="submit" name="search">検索</button></td>
            </tr>
        </table>
    </form>
</div>
```
1. <form action>でフォームを指定
1. {% csrf_token %}を忘れない

---

**検索結果表示**
```html
<tr>
    <th>得意先コード</th>
    <td>{{item.customer_code}}</td>
</tr>
```
1. for item in data内を上記のように書き換えるだけでOK

---

**エラーメッセージ**
```html
     {% if message %}
    <div class="customer-code-check">
        <span style="color: red;">{{ message }}</span>
        <br>
        <button onclick="location.href='{% url 'CustomerSearch' %}'">
            戻る
        </button>
    </div>
    {% endif %}
```
1. if message = view側のmessageに値がある場合表示する

### 確認を行う
**⚠セッションを使用するため「python manage.py migrate」を実行すること**
1. 検索機能部分でF5を押してもフォームを再送信しない
1. F12のネットワークから、POST>GETの動きになっているかを確認
