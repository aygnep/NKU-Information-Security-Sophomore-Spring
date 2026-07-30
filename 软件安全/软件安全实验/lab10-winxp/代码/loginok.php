<?php
$loginok = 0;
$conn = mysql_connect("localhost", "root", "123456");
$username = $_POST['username'];
$pwd = $_POST['pwd'];
$SQLStr = "SELECT * FROM userinfo where username='$username' and password='$pwd'";
$result = mysql_db_query("testDB", $SQLStr, $conn);

if ($row = mysql_fetch_array($result))
{
    $loginok = 1;
}

mysql_free_result($result);
mysql_close($conn);

if ($loginok == 1)
{
?>
<script>
alert("login succes");
window.location.href="sys.php";
</script>
<?php
}
else
{
?>
<script>
alert("login failed");
history.back();
</script>
<?php
}
?>