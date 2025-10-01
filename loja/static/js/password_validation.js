document.addEventListener('DOMContentLoaded', function() {
    const passwordInput = document.getElementById('id_password1');
    const passwordChecklist = document.getElementById('password-checklist');

    if (passwordInput && passwordChecklist) {
        const lengthCheck = document.getElementById('length-check');
        const upperCheck = document.getElementById('upper-check');
        const lowerCheck = document.getElementById('lower-check');
        const numberCheck = document.getElementById('number-check');
        const specialCheck = document.getElementById('special-check');

        const checks = [
            { el: lengthCheck, regex: /.{8,}/ },
            { el: upperCheck, regex: /[A-Z]/ },
            { el: lowerCheck, regex: /[a-z]/ },
            { el: numberCheck, regex: /[0-9]/ },
            { el: specialCheck, regex: /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]+/ },
        ];

        passwordInput.addEventListener('keyup', function() {
            const password = this.value;

            checks.forEach(check => {
                const icon = check.el.querySelector('i');
                if (check.regex.test(password)) {
                    check.el.classList.add('text-success');
                    icon.classList.remove('bi-x-circle-fill');
                    icon.classList.add('bi-check-circle-fill');
                } else {
                    check.el.classList.remove('text-success');
                    icon.classList.remove('bi-check-circle-fill');
                    icon.classList.add('bi-x-circle-fill');
                }
            });
        });
    }
});