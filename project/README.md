# Как белки в Центральном парке реагируют на людей

Автор: kmatveev0

В какую смену белки чаще не реагировали на людей? Менялась ли эта доля, когда белки ели или искали еду?

Для проекта я взял [данные переписи белок в Нью-Йорке за 2018 год](https://catalog.data.gov/dataset/2018-central-park-squirrel-census-squirrel-data). В [source.csv](data/source.csv) одна строка соответствует одному наблюдению. Если в столбце Indifferent стоит true, значит, по словам наблюдателя, белка не обратила внимания на человека.

Для запуска нужны Python, NumPy и Matplotlib. Из папки проекта выполнить

~~~sh
python -m pip install numpy matplotlib
python -B -X utf8 src/analysis.py
~~~

Результаты появятся в [answers.txt](results/answers.txt), графики в папке [charts](charts/). Выводы записаны в [report.md](report.md).

[Дашборд в Yandex DataLens](https://datalens.yandex/ucycvyoerp1cc?_share_link=public)

[Dashboard screenshot](dashboard/dashboard.png)
