# Автовосстановление Wi-Fi 5 GHz на NC-1613 EAEU

## Проблема

На Netcraze Air NC-1613 EAEU после переназначения/повторной инициализации PCIe Wi-Fi 5 GHz имя PHY менялось (например, `phy1` / `phy2`). При этом интерфейс 5 GHz мог перестать работать или исчезнуть, а обычная проверка по имени PHY становилась ненадёжной.

В установленной системе радиомодуль 5 GHz определяется по постоянному PCI-пути:

```
pci0000:00/0000:00:00.0/0000:01:00.0
```

В текущей конфигурации он привязан к драйверу `mt7615e`, а интерфейс AP обычно называется `phy2-ap0`. Имя PHY не следует считать постоянным.

## Решение: cron watchdog

Добавлен пользовательский скрипт `/usr/bin/wifi5-watchdog`, запускаемый cron раз в минуту. Он проверяет:

- найден ли сетевой интерфейс, связанный с PCI-устройством `0000:01:00.0`;
- сообщает ли netifd, что `radio1` включено;
- привязан ли PCI-девайс к драйверу `mt7615e`;
- находится ли интерфейс в состоянии `up`;
- отвечает ли команда `iw dev <интерфейс> info`;
- присутствуют ли в недавнем системном журнале некоторые характерные сообщения о сбоях драйвера/прошивки.

После трёх последовательных неуспешных проверок watchdog выполняет тот же базовый цикл восстановления, который использовался вручную:

```sh
wifi down radio1
sleep 3
wifi up radio1
```

### Установка

Следующая команда устанавливает скрипт и расписание cron:

```sh
cat > /usr/bin/wifi5-watchdog <<'EOF'
#!/bin/sh
DEV="0000:01:00.0"
IF=""
for N in /sys/class/net/*; do
 [ "$(readlink -f "$N/phy80211/device" 2>/dev/null | grep -c "$DEV")" -gt 0 ] && IF="${N##*/}"
done
BAD=0
[ -n "$IF" ] || BAD=1
[ "$(ubus call network.wireless status | jsonfilter -e '@.radio1.up' 2>/dev/null)" = "true" ] || BAD=1
[ -e "/sys/bus/pci/drivers/mt7615e/$DEV" ] || BAD=1
if [ -n "$IF" ]; then
 [ "$(cat "/sys/class/net/$IF/operstate" 2>/dev/null)" = "up" ] || BAD=1
 iw dev "$IF" info >/dev/null 2>&1 || BAD=1
fi
if logread -l 100 2>/dev/null | grep -qiE 'mt7615.*(timeout|failed|crash|reset)|firmware.*(crash|failed)'; then BAD=1; fi
N=$(cat /tmp/wifi5-fail 2>/dev/null)
N=${N:-0}
if [ "$BAD" = 0 ]; then
 echo 0 > /tmp/wifi5-fail
 exit 0
fi
N=$((N+1))
echo "$N" > /tmp/wifi5-fail
if [ "$N" -ge 3 ]; then
 logger -t wifi5-watchdog "5GHz fault detected; restarting radio1"
 wifi down radio1
 sleep 3
 wifi up radio1
 echo 0 > /tmp/wifi5-fail
fi
EOF
chmod +x /usr/bin/wifi5-watchdog
grep -q wifi5-watchdog /etc/crontabs/root || echo '* * * * * /usr/bin/wifi5-watchdog' >> /etc/crontabs/root
/etc/init.d/cron restart
```

### Ограничения

Это эвристический watchdog, а не полноценный тест передачи данных. `iw dev <интерфейс> info` подтверждает доступность интерфейса через nl80211, но не доказывает, что клиент может передавать трафик. Он может не обнаружить зависание, при котором интерфейс и драйвер формально остаются в состоянии `up`.

Проверка журнала анализирует последние 100 строк; повторяющаяся в этом окне ошибка может вызвать срабатывание watchdog даже при восстановившемся интерфейсе. Перед использованием в другой сборке следует проверить PCI-путь, имя драйвера, имя UCI-радио (`radio1`) и доступность команд `iw`, `ubus`, `jsonfilter`.

Скрипт не меняет настройки 2,4 GHz, Xray, firewall или маршрутизации. Перезапуск `radio1` временно отключает Wi-Fi 5 GHz и переподнимает его.

## Диагностика

```sh
logread -e wifi5-watchdog
cat /tmp/wifi5-fail
ubus call network.wireless status
iw dev
```
