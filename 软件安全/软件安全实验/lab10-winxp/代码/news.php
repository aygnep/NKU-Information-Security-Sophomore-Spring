<?php
$conn = mysql_connect("localhost", "root", "123456");
$newsid = $_GET['newsid'];
$SQLStr = "select * from news where newsid=$newsid";
$result = mysql_db_query("testDB", $SQLStr, $conn);

if ($row = mysql_fetch_array($result))
{
    mysql_data_seek($result, 0);
    while ($row = mysql_fetch_row($result))
    {
        echo "$row[1]<br>";
        echo "$row[2]<br>";
    }
}

mysql_free_result($result);
mysql_close($conn);
?>