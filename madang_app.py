import streamlit as st
import pandas as pd
import time
import os

# -------------------------------------------------------------
# 1. 데이터 로드 및 '강영인' 자동 추가 로직
# -------------------------------------------------------------
def load_data():
    # 파일명 대소문자 정확히 일치시킴 (Book_madang.csv 등)
    if not os.path.exists('Book_madang.csv'): return None, None, None

    # CSV 읽기 (대문자 B, C, O 주의!)
    df_book = pd.read_csv('Book_madang.csv', skipinitialspace=True)
    df_cust = pd.read_csv('Customer_madang.csv', skipinitialspace=True)
    df_orders = pd.read_csv('Orders_madang.csv', skipinitialspace=True)

    # [핵심 기능] '강영인' 고객이 명단에 없으면 자동 추가
    if '강영인' not in df_cust['name'].values:
        # 새 ID 생성
        new_id = df_cust['custid'].max() + 1
        
        # 새 고객 데이터 생성
        new_user = pd.DataFrame([{
            'custid': new_id,
            'name': '강영인',
            'address': '대한민국 인천', 
            'phone': '010-7777-7777'
        }])
        
        # 데이터 합치기
        df_cust = pd.concat([df_cust, new_user], ignore_index=True)
        
        # ★ 저장할 때도 정확한 파일명 사용
        df_cust.to_csv('Customer_madang.csv', index=False, encoding='utf-8-sig')
        print(f"🎉 신규 고객 '강영인' (ID:{new_id}) 자동 추가 완료!")

    return df_book, df_cust, df_orders

# -------------------------------------------------------------
# 2. 앱 화면 구성
# -------------------------------------------------------------
st.set_page_config(page_title="마당서점", layout="wide")
st.title("📚 마당서점 관리 시스템 (Final)")

df_book, df_cust, df_orders = load_data()

if df_book is None:
    st.error("오류: Book_madang.csv 파일이 없습니다. 파일명의 대소문자를 확인해주세요!")
    st.stop()

# 탭 메뉴
tab1, tab2 = st.tabs(["📋 고객 명단 & 조회", "💳 주문 입력"])

# [Tab 1] 고객 명단 및 조회
with tab1:
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        st.subheader("전체 고객 명단")
        st.dataframe(df_cust, use_container_width=True)
        
    with col2:
        st.subheader("🔍 주문 내역 조회")
        search_name = st.text_input("고객 이름 검색 (예: 강영인)")
        
        if search_name:
            # 이름 포함 검색
            results = df_cust[df_cust['name'].str.contains(search_name)]
            
            if not results.empty:
                for idx, row in results.iterrows():
                    cid = row['custid']
                    cname = row['name']
                    st.success(f"선택된 고객: {cname} (ID: {cid})")
                    
                    # 주문 내역 찾기
                    my_orders = df_orders[df_orders['custid'] == cid]
                    
                    if not my_orders.empty:
                        # 책 정보 합치기 (Merge)
                        merged = pd.merge(my_orders, df_book, on='bookid')
                        show_df = merged[['orderdate', 'bookname', 'saleprice', 'publisher']]
                        show_df.columns = ['주문일자', '책제목', '판매가', '출판사']
                        st.dataframe(show_df, use_container_width=True)
                    else:
                        st.info("구매 기록이 없습니다.")
                    st.divider()
            else:
                st.warning("검색된 고객이 없습니다.")

# [Tab 2] 주문 입력
with tab2:
    st.subheader("💳 새로운 주문 등록")
    
    # 고객 선택
    cust_list = [f"{row['custid']} : {row['name']}" for i, row in df_cust.iterrows()]
    sel_cust = st.selectbox("구매 고객", cust_list)
    
    # 책 선택
    book_list = [f"{row['bookid']} : {row['bookname']} : {row['price']}원" for i, row in df_book.iterrows()]
    sel_book = st.selectbox("구매 서적", book_list)
    
    # 가격 입력
    default_price = int(sel_book.split(" : ")[2].replace("원",""))
    sale_price = st.number_input("판매 가격", value=default_price, step=100)
    
    if st.button("주문 완료"):
        # 데이터 파싱
        cid = int(sel_cust.split(" : ")[0])
        bid = int(sel_book.split(" : ")[0])
        today = time.strftime('%Y-%m-%d')
        
        # 주문번호 생성
        new_oid = df_orders['orderid'].max() + 1 if not df_orders.empty else 1
        
        # 데이터 추가
        new_row = pd.DataFrame([{
            'orderid': new_oid, 'custid': cid, 'bookid': bid,
            'saleprice': int(sale_price), 'orderdate': today
        }])
        
        df_orders = pd.concat([df_orders, new_row], ignore_index=True)
        
        # ★ 저장할 때도 정확한 파일명 사용 (Orders_madang.csv)
        df_orders.to_csv('Orders_madang.csv', index=False, encoding='utf-8-sig')
        
        st.balloons()
        st.success(f"주문 저장 완료! (주문번호: {new_oid})")
        time.sleep(1)
        st.rerun()
