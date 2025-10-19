const express = require('express');
const cors = require('cors');
const XLSX = require('xlsx');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = 3000;
const EXCEL_FILE = 'users.xlsx';

app.use(cors());
app.use(express.json());
app.use(express.static('.'));

function generateId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
}

function findUser(username, password) {
    if (!fs.existsSync(EXCEL_FILE)) return null;
    const workbook = XLSX.readFile(EXCEL_FILE);
    const worksheet = workbook.Sheets[workbook.SheetNames[0]];
    const users = XLSX.utils.sheet_to_json(worksheet);
    return users.find(user => user.Username === username && user.Password === password);
}

function findUserByEmailOrPhone(value) {
    if (!fs.existsSync(EXCEL_FILE)) return null;
    const workbook = XLSX.readFile(EXCEL_FILE);
    const worksheet = workbook.Sheets[workbook.SheetNames[0]];
    const users = XLSX.utils.sheet_to_json(worksheet);
    return users.find(user => user.Email === value || user.Phone === value);
}

app.post('/login', (req, res) => {
    const { username, password } = req.body;
    const user = findUser(username, password);
    if (user) {
        res.json({ success: true, message: 'Login successful', user });
    } else {
        res.json({ success: false, message: 'Invalid credentials' });
    }
});

app.post('/register', (req, res) => {
    const data = req.body;
    let workbook, worksheet, users = [];
    
    if (fs.existsSync(EXCEL_FILE)) {
        workbook = XLSX.readFile(EXCEL_FILE);
        worksheet = workbook.Sheets[workbook.SheetNames[0]];
        users = XLSX.utils.sheet_to_json(worksheet);
    }
    
    const existingUser = users.find(user => user.Username === data.username || user.Email === data.email);
    if (existingUser) {
        return res.json({ success: false, message: 'User already exists' });
    }
    
    users.push({
        Name: data.name,
        Phone: data.phone,
        Email: data.email,
        Username: data.username,
        Password: data.password
    });
    
    worksheet = XLSX.utils.json_to_sheet(users);
    workbook = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(workbook, worksheet, 'Sheet1');
    XLSX.writeFile(workbook, EXCEL_FILE);
    
    res.json({ success: true, message: 'Registration successful' });
});

app.post('/forgot-password', (req, res) => {
    const { value } = req.body;
    const user = findUserByEmailOrPhone(value);
    if (user) {
        res.json({ message: 'Reset instructions sent to your registered email/phone' });
    } else {
        res.json({ message: 'No account found with this email or phone number' });
    }
});

app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
});
