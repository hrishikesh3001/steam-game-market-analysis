use steam_market;
show tables;

select g.genre_name, count(*) as games
from game_genres as gg
join genres as g
on g.genre_id = gg.genre_id
where g.genre_type = 'genre'
group by g.genre_name
order by games desc;

select publishers, count(*) as titles
from games
where in_scope and publishers is not null
group by publishers
order by titles desc
limit 15;	

select sum(developers = publishers) as self_published, count(*) as total
from games
where in_scope and developers is not null and publishers is not null;

-- publishers grouped by size, with how many games each group holds
with pub as (
  select publishers, count(*) as titles
  from games
  where in_scope and publishers is not null
  group by publishers
)
select case when titles = 1 then '1'
            when titles <= 5 then '2-5'
            when titles <= 20 then '6-20'
            when titles <= 100 then '21-100'
            else '100+' end as titles_bucket,
       count(*) as publishers,
       sum(titles) as games
from pub
group by titles_bucket
order by min(titles);

-- how do well-known publishers look in this data
select publishers, count(*) as titles, sum(developers = publishers) as self_published
from games
where in_scope and publishers in ('Valve', 'Electronic Arts', 'Ubisoft', 'Square Enix', 'Capcom',
      'SEGA', 'Devolver Digital', 'Bethesda Softworks', 'Xbox Game Studios',
      'Sony Interactive Entertainment', 'Paradox Interactive')
group by publishers
order by titles desc;