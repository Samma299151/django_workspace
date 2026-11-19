from django import forms

# 得意先検索用フォーム
class CustomerSearchForm(forms.Form):
    customer_code = forms.CharField(max_length=6, label='得意先コード')

# 得意先登録用フォーム
class CustomerRegistForm(forms.Form):
    customer_code = forms.CharField(max_length=6, label='得意先コード')
    customer_name = forms.CharField(max_length=20, label='得意先名')
    customer_telno = forms.CharField(max_length=13, label='電話番号')
    customer_postalcode = forms.CharField(max_length=8, label='郵便番号')
    customer_address = forms.CharField(max_length=40, label='住所')

# ログイン用フォーム
class UserLoginForm(forms.Form):
    employee_no = forms.CharField(max_length=6, label="従業員番号")
    password = forms.CharField(max_length=8, label="パスワード")