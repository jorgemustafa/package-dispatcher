document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('packageForm');
    const inputs = form.querySelectorAll('input[type="number"]');
    const preview = document.getElementById('preview');
    const previewContent = document.getElementById('previewContent');

    // Classification function (matches server-side logic)
    function classifyPackage(width, height, length, mass) {
        const volume = width * height * length;

        // Check if package is bulky
        const isBulky = volume >= 1000000 || width >= 150 || height >= 150 || length >= 150;

        // Check if package is heavy
        const isHeavy = mass >= 20;

        // Determine classification
        let classification, reason;

        if (isBulky && isHeavy) {
            classification = "REJECTED";
            reason = "Package is both bulky and heavy";
        } else if (isBulky || isHeavy) {
            classification = "SPECIAL";
            if (isBulky && !isHeavy) {
                reason = "Package is bulky but not heavy";
            } else {
                reason = "Package is heavy but not bulky";
            }
        } else {
            classification = "STANDARD";
            reason = "Package is neither bulky nor heavy";
        }

        return {
            classification,
            reason,
            volume,
            isBulky,
            isHeavy
        };
    }

    // Update preview when inputs change
    function updatePreview() {
        const width = parseFloat(document.getElementById('width').value) || 0;
        const height = parseFloat(document.getElementById('height').value) || 0;
        const length = parseFloat(document.getElementById('length').value) || 0;
        const mass = parseFloat(document.getElementById('mass').value) || 0;

        if (width > 0 && height > 0 && length > 0 && mass > 0) {
            const result = classifyPackage(width, height, length, mass);

            // Here in the three next conditionals we could use ternary operators, would be better
            let classificationClass
             if (result.classification === 'STANDARD')
                 classificationClass = 'text-success'
            else if (result.classification === 'SPECIAL'){
                classificationClass = 'text-warning'
            } else {
                classificationClass = 'text-danger'
            }

            let bulkyText;
            if (result.isBulky) {
                bulkyText = 'Yes';
            } else {
                bulkyText = 'No';
            }

            let heavyText;
            if (result.isHeavy) {
                heavyText = 'Yes';
            } else {
                heavyText = 'No';
            }

            previewContent.innerHTML = `
                <div class="preview-classification ${classificationClass}">
                    ${result.classification}
                </div>
                <div class="preview-reason text-muted">
                    ${result.reason}
                </div>
                <div class="preview-details">
                    <small>
                        Volume: ${result.volume.toLocaleString()} cm³<br>
                        Bulky: ${bulkyText} | Heavy: ${heavyText}
                    </small>
                </div>
            `;

            preview.classList.remove('d-none');
        } else {
            preview.classList.add('d-none');
        }
    }

    // Add event listeners to all inputs
    inputs.forEach(input => {
        input.addEventListener('input', updatePreview);
        input.addEventListener('change', updatePreview);
    });

    // Form validation
    form.addEventListener('submit', function(e) {
        let isValid = true;
        const errorMessages = [];

        inputs.forEach(input => {
            const value = parseFloat(input.value);
            if (isNaN(value) || value <= 0) {
                isValid = false;
                input.classList.add('is-invalid');
                errorMessages.push(`${input.labels[0].textContent} must be a positive number`);
            } else {
                input.classList.remove('is-invalid');
            }
        });

        if (!isValid) {
            e.preventDefault();
            alert('Please fix the following errors:\n' + errorMessages.join('\n'));
        }
    });

    // Add animation to stacks when page loads
    function animateStacks() {
        const packages = document.querySelectorAll('.package-box');
        packages.forEach((pkg, index) => {
            pkg.style.animationDelay = `${index * 0.1}s`;
        });
    }

    animateStacks();

    // Auto-refresh stats every 30 seconds (optional enhancement)
    function refreshStats() {
        fetch('/api/stats')
            .then(response => response.json())
            .then(data => {
                // Update counts if they've changed
                const standardCount = document.querySelector('.standard-stack').parentElement.querySelector('.stack-count');
                const specialCount = document.querySelector('.special-stack').parentElement.querySelector('.stack-count');
                const rejectedCount = document.querySelector('.rejected-stack').parentElement.querySelector('.stack-count');

                if (standardCount && standardCount.textContent !== data.standard.toString()) {
                    standardCount.textContent = data.standard;
                }
                if (specialCount && specialCount.textContent !== data.special.toString()) {
                    specialCount.textContent = data.special;
                }
                if (rejectedCount && rejectedCount.textContent !== data.rejected.toString()) {
                    rejectedCount.textContent = data.rejected;
                }
            })
            .catch(error => {
                console.log('Stats refresh failed:', error);
            });
    }

    // Refresh stats every 30 seconds
    setInterval(refreshStats, 30000);
});
