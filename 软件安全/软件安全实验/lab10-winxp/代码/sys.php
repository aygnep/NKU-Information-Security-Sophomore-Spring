<?php
$conn = mysql_connect("localhost", "root", "123456");
?>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=gb2312" />
<title>主页</title>
</head>
<body>
<div align="center">
  <table width="900" border="0" cellspacing="0" cellpadding="0">
    <tr>
      <td height="40">
        <form id="form1" name="form1" method="post" action="add.php">
          <div align="right">
            新闻标题：
            <input name="topic" type="text" id="topic" size="50" />
            <br>
            新闻内容：
            <textarea name="content" cols="60" rows="8" id="content"></textarea><br>
            <input type="submit" name="Submit" value="添加" />
          </div>
        </form>
      </td>
    </tr>
<?php
$SQLStr = "select * from news";
$result = mysql_db_query("testDB", $SQLStr, $conn);
if ($row = mysql_fetch_array($result))
{
    mysql_data_seek($result, 0);
    while ($row = mysql_fetch_row($result))
    {
?>
    <tr>
      <td><?php echo $row[0] ?></td>
      <td><?php echo $row[1] ?></td>
      <td><a href="del.php?newsid=<?php echo $row[0] ?>">删除</a></td>
    </tr>
<?php
    }
}
mysql_free_result($result);
mysql_close($conn);
?>
  </table>
</div>
</body>
</html>