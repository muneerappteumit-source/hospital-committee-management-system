
document.addEventListener('alpine:init', () => {

    Alpine.data('loginApp', () => ({
        showPassword: false
    }));

});



// Read biography content from Summernote or a regular textarea.
function getMemberBio(selector) {
    const field = $(selector);

    if (field.length && field.next('.note-editor').length) {
        return field.summernote('code');
    }

    return field.val() || '';
}

// Set biography content in Summernote or a regular textarea.
function setMemberBio(selector, value) {
    const field = $(selector);
    const content = value || '';

    if (field.length && field.next('.note-editor').length) {
        field.summernote('code', content);
    } else {
        field.val(content);
    }
}

$(document).ready(function () {

    const API_URL = 'http://127.0.0.1:8000/api';

    let documentsById = {};
    let currentProfile = null;
    let members = [];
    let currentMemberPage = 1;
    let designationsById = {};


    // Get the saved authentication token.
    function getToken() {

        return localStorage.getItem('access_token');

    }


    // Display a message.
    function showMessage(element, message, type) {

        $(element)
            .removeClass('d-none alert-success alert-danger alert-warning')
            .addClass('alert-' + type)
            .text(message);

    }


    // Safely escape text before displaying it in HTML.
    function escapeHtml(value) {

        return String(value ?? '').replace(/[&<>"']/g, function (character) {

            const replacements = {
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                '"': '&quot;',
                "'": '&#39;'
            };

            return replacements[character];

        });

    }


    // Convert file size into KB or MB.
    function formatFileSize(bytes) {

        if (!bytes) {
            return '0 KB';
        }

        if (bytes < 1024 * 1024) {
            return (bytes / 1024).toFixed(1) + ' KB';
        }

        return (bytes / (1024 * 1024)).toFixed(2) + ' MB';

    }


    // Format dates as D_mon_YYYY without changing stored dates.
    function formatDate(dateValue) {

        if (!dateValue) {
            return 'Not available';
        }

        const datePart = String(dateValue).split('T')[0];
        const match = datePart.match(/^(\d{4})-(\d{2})-(\d{2})$/);

        if (!match) {
            return 'Not available';
        }

        const year = match[1];
        const month = Number(match[2]);
        const day = Number(match[3]);

        const months = [
            'jan', 'feb', 'mar', 'apr', 'may', 'jun',
            'jul', 'aug', 'sep', 'oct', 'nov', 'dec'
        ];

        if (month < 1 || month > 12 || day < 1 || day > 31) {
            return 'Not available';
        }

        return `${day}_${months[month - 1]}_${year}`;
    }


// Display the dashboard and member profile.
function showDashboard(user) {

    $('#loginView').addClass('d-none');
    $('#dashboardView').removeClass('d-none');

    currentProfile = user;

    $('#addMemberButton').toggleClass('d-none', user.is_admin !== true);
    $("#reportsCard").toggleClass("d-none", user.is_admin !== true);

    $('#dashboardName').text(user.name || 'Member');

    renderProfile(user);

    loadDocuments();
    loadMembers();

}


// Display the member's profile information.
function renderProfile(user) {

    $('#profileName').text(user.name || 'Not available');
    $('#profileEmail').text(user.email || 'Not available');

    $('#profileCode').text(
        user.member_code || user.code || 'Not available'
    );

    $('#profileId').text(
        user.mid ?? user.id ?? 'Not available'
    );

    $('#profileDoj').text(formatDate(user.doj));
    $('#profileGender').text(user.gender || 'Not available');
    $('#profileAddress').text(user.address || 'Not available');
    $('#profileBio').text(user.short_bio || 'Not available');

    // Display the saved profile picture.
    const picture = $('#profilePicture');

    if (user.profile_pic) {
        const imageUrl = 'http://127.0.0.1:8000/' +
            String(user.profile_pic).replace(/^\/+/, '');

        picture.attr('src', imageUrl + '?t=' + Date.now())
               .removeClass('d-none');
    } else {
        picture.attr('src', '').addClass('d-none');
    }

}


// Upload the logged-in member's profile picture.
$('#uploadProfilePictureButton').on('click', function () {

    const fileInput = $('#profilePictureFile')[0];
    const file = fileInput.files[0];
    const button = $(this);
    const token = getToken();

    $('#profilePictureMessage').addClass('d-none');

    if (!token) {
        showMessage('#profilePictureMessage', 'Please log in again.', 'danger');
        return;
    }

    if (!file) {
        showMessage('#profilePictureMessage', 'Please select a picture.', 'danger');
        return;
    }

    if (file.size > 5 * 1024 * 1024) {
        showMessage('#profilePictureMessage', 'Maximum picture size is 5 MB.', 'danger');
        return;
    }

    const allowed = ['jpg', 'jpeg', 'png', 'webp'];
    const extension = file.name.split('.').pop().toLowerCase();

    if (!allowed.includes(extension)) {
        showMessage('#profilePictureMessage', 'Only JPG, PNG, and WEBP images are allowed.', 'danger');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    button.prop('disabled', true).text('Uploading...');

    $.ajax({
        url: API_URL + '/members/me/profile-picture/',
        method: 'POST',
        headers: {
            Authorization: 'Bearer ' + token
        },
        data: formData,
        processData: false,
        contentType: false,

        success: function (response) {
            currentProfile = response;
            renderProfile(response);
            fileInput.value = '';

            showMessage(
                '#profilePictureMessage',
                'Profile picture uploaded successfully.',
                'success'
            );
        },

        error: function (xhr) {
            const message = xhr.responseJSON && xhr.responseJSON.detail
                ? xhr.responseJSON.detail
                : 'Profile picture upload failed.';

            showMessage('#profilePictureMessage', message, 'danger');
            console.error('Profile picture upload error:', xhr.responseText);
        },

        complete: function () {
            button.prop('disabled', false).text('Upload Picture');
        }
    });
});


// Open the profile editing form.
$('#editProfileButton').on('click', function () {

    if (!currentProfile) {
        return;
    }

    $('#editName').val(currentProfile.name || '');
    $('#editEmail').val(currentProfile.email || '');
    $('#editDoj').val(currentProfile.doj || '');
    $('#editGender').val(currentProfile.gender || '');
    $('#editAddress').val(currentProfile.address || '');
    $('#editBio').val(currentProfile.short_bio || '');

    $('#profileEditMessage').addClass('d-none');

    $('#profileDisplay').addClass('d-none');
    $('#editProfileForm').removeClass('d-none');

});


// Cancel profile editing.
$('#cancelProfileButton').on('click', function () {

    $('#editProfileForm').addClass('d-none');
    $('#profileDisplay').removeClass('d-none');

});


// Save the updated member profile.
$('#editProfileForm').on('submit', function (event) {

    event.preventDefault();

    const token = getToken();

    if (!token) {
        showMessage(
            '#profileEditMessage',
            'Your session has expired. Please log in again.',
            'danger'
        );
        return;
    }

    const updatedData = {

        name: $('#editName').val().trim(),

        email: $('#editEmail').val().trim(),

        doj: $('#editDoj').val() || null,

        gender: $('#editGender').val() || null,

        address: $('#editAddress').val().trim(),

        short_bio: $('#editBio').val().trim()

    };

    const saveButton = $('#saveProfileButton');

    saveButton.prop('disabled', true);
    saveButton.text('Saving...');

    $.ajax({

        url: API_URL + '/members/me/profile/',

        method: 'PUT',

        contentType: 'application/json',

        data: JSON.stringify(updatedData),

        headers: {
            Authorization: 'Bearer ' + token
        },

        success: function (updatedUser) {

            currentProfile = updatedUser;

            localStorage.setItem(
                'current_user',
                JSON.stringify(updatedUser)
            );

            $('#dashboardName').text(
                updatedUser.name || 'Member'
            );

            renderProfile(updatedUser);

            $('#editProfileForm').addClass('d-none');
            $('#profileDisplay').removeClass('d-none');

            showMessage(
                '#profileEditMessage',
                'Profile updated successfully!',
                'success'
            );

            // Hide the form after a successful update.
            $('#profileEditMessage').addClass('d-none');

        },

        error: function (xhr) {

            const detail = xhr.responseJSON?.detail;

            const errorMessage = Array.isArray(detail)
                ? detail.map(item => item.msg).join(', ')
                : detail || 'Could not update profile. Please try again.';

            showMessage(
                '#profileEditMessage',
                errorMessage,
                'danger'
            );

        },

        complete: function () {

            saveButton.prop('disabled', false);

            saveButton.html(
                '<i class="bi bi-check-circle me-1"></i>Save Changes'
            );

        }

    });

});




    // Show the login page.
    function showLogin() {

        $('#dashboardView').addClass('d-none');
        $('#loginView').removeClass('d-none');

    }


    // Load documents belonging to the logged-in member.
    function loadDocuments() {

        const token = getToken();

        if (!token) {
            return;
        }

        $('#documentsTable').addClass('d-none');

        $('#documentsMessage')
            .removeClass('d-none text-danger')
            .text('Loading documents...');

        $.ajax({

            url: API_URL + '/members/me/documents/',
            method: 'GET',

            headers: {
                Authorization: 'Bearer ' + token
            },

            success: function (response) {

                const documents = response.documents || [];

                documentsById = {};

                $('#documentsTableBody').empty();

                if (documents.length === 0) {

                    $('#documentsTable').addClass('d-none');

                    $('#documentsMessage')
                        .removeClass('d-none text-danger')
                        .text('You have not uploaded any documents yet.');

                    return;

                }

                documents.forEach(function (doc) {

                    documentsById[doc.id] = doc;

                    const row = `
                        <tr>
                            <td>${escapeHtml(doc.original_name)}</td>

                            <td>${escapeHtml(doc.document_type)}</td>

                            <td>${escapeHtml(formatDate(doc.uploaded_at))}</td>

                            <td>${escapeHtml(formatFileSize(doc.file_size))}</td>

                            <td>
                                <button
                                    class="btn btn-sm btn-outline-success download-document me-1"
                                    data-id="${Number(doc.id)}"
                                    title="Download"
                                >
                                    <i class="bi bi-download"></i>
                                </button>

                                <button
                                    class="btn btn-sm btn-outline-danger delete-document"
                                    data-id="${Number(doc.id)}"
                                    title="Delete"
                                >
                                    <i class="bi bi-trash"></i>
                                </button>
                            </td>
                        </tr>
                    `;

                    $('#documentsTableBody').append(row);

                });

                $('#documentsMessage').addClass('d-none');
                $('#documentsTable').removeClass('d-none');

            },

            error: function (xhr) {

                $('#documentsTable').addClass('d-none');

                if (xhr.status === 401) {

                    $('#documentsMessage')
                        .removeClass('text-muted')
                        .addClass('text-danger')
                        .text('Your session has expired. Please log in again.');

                    localStorage.removeItem('access_token');
                    localStorage.removeItem('current_user');

                    showLogin();

                    return;

                }

                $('#documentsMessage')
                    .removeClass('text-muted')
                    .addClass('text-danger')
                    .text('Could not load documents. Please try again.');

                console.error('Document loading error:', xhr.responseText);

            }

        });

    }


    // Upload a document.
    $('#documentUploadForm').on('submit', function (event) {

        event.preventDefault();

        const token = getToken();

        const fileInput = $('#documentFile')[0];
        const file = fileInput.files[0];
        const documentType = $('#documentType').val();

        const uploadButton = $('#uploadDocumentButton');

        $('#documentMessage').addClass('d-none');

        if (!token) {

            showMessage(
                '#documentMessage',
                'Please log in again.',
                'danger'
            );

            return;

        }

        if (!documentType || !file) {

            showMessage(
                '#documentMessage',
                'Please select a document type and a file.',
                'danger'
            );

            return;

        }

        // Check the 10 MB limit before sending.
        if (file.size > 10 * 1024 * 1024) {

            showMessage(
                '#documentMessage',
                'The maximum file size is 10 MB.',
                'danger'
            );

            return;

        }

        const allowedExtensions = [
            'pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx'
        ];

        const extension = file.name.split('.').pop().toLowerCase();

        if (!allowedExtensions.includes(extension)) {

            showMessage(
                '#documentMessage',
                'This file type is not allowed.',
                'danger'
            );

            return;

        }

        const formData = new FormData();

        formData.append('file', file);
        formData.append('document_type', documentType);

        uploadButton
            .prop('disabled', true)
            .html(
                '<span class="spinner-border spinner-border-sm me-2"></span>Uploading...'
            );


        $.ajax({

            url: API_URL + '/members/me/documents/',
            method: 'POST',

            headers: {
                Authorization: 'Bearer ' + token
            },

            data: formData,
            processData: false,
            contentType: false,

            success: function (response) {

                showMessage(
                    '#documentMessage',
                    response.message || 'Document uploaded successfully.',
                    'success'
                );

                $('#documentUploadForm')[0].reset();

                loadDocuments();

            },

            error: function (xhr) {

                let message = 'Document upload failed.';

                if (xhr.responseJSON && xhr.responseJSON.detail) {
                    message = xhr.responseJSON.detail;
                }

                showMessage(
                    '#documentMessage',
                    message,
                    'danger'
                );

                console.error('Upload error:', xhr.responseText);

            },

            complete: function () {

                uploadButton
                    .prop('disabled', false)
                    .html(
                        '<i class="bi bi-upload me-2"></i>Upload Document'
                    );

            }

        });

    });


    // Download a document.
    $('#documentsTableBody').on('click', '.download-document', function () {

        const documentId = Number($(this).data('id'));
        const doc = documentsById[documentId];
        const token = getToken();

        if (!doc || !token) {
            return;
        }

        const downloadButton = $(this);

        downloadButton.prop('disabled', true);

        $.ajax({

            url: API_URL + '/members/me/documents/' +
                documentId + '/download',

            method: 'GET',

            headers: {
                Authorization: 'Bearer ' + token
            },

            xhrFields: {
                responseType: 'blob'
            },

            success: function (blob, status, xhr) {

                const objectUrl = URL.createObjectURL(blob);

                const link = document.createElement('a');

                link.href = objectUrl;
                link.download = doc.original_name;

                document.body.appendChild(link);

                link.click();

                link.remove();

                URL.revokeObjectURL(objectUrl);

            },

            error: function (xhr) {

                alert('Could not download this document.');

                console.error('Download error:', xhr.responseText);

            },

            complete: function () {

                downloadButton.prop('disabled', false);

            }

        });

    });


    // Delete a document.
    $('#documentsTableBody').on('click', '.delete-document', function () {

        const documentId = Number($(this).data('id'));
        const doc = documentsById[documentId];
        const token = getToken();

        if (!doc || !token) {
            return;
        }

        const confirmed = confirm(
            'Are you sure you want to delete "' +
            doc.original_name +
            '"? This action cannot be undone.'
        );

        if (!confirmed) {
            return;
        }

        const deleteButton = $(this);

        deleteButton.prop('disabled', true);

        $.ajax({

            url: API_URL + '/members/me/documents/' + documentId,

            method: 'DELETE',

            headers: {
                Authorization: 'Bearer ' + token
            },

            success: function (response) {

                showMessage(
                    '#documentsMessage',
                    response.message || 'Document deleted successfully.',
                    'success'
                );

                loadDocuments();

            },

            error: function (xhr) {

                let message = 'Could not delete this document.';

                if (xhr.responseJSON && xhr.responseJSON.detail) {
                    message = xhr.responseJSON.detail;
                }

                alert(message);

                console.error('Delete error:', xhr.responseText);

                deleteButton.prop('disabled', false);

            }

        });

    });


    // Refresh the document list.
    $('#refreshDocumentsButton').on('click', function () {

        loadDocuments();

    });


    // Check whether a user is already logged in.
    function checkExistingLogin() {

        const token = getToken();

        if (!token) {

            showLogin();
            return;

        }

        $.ajax({

            url: API_URL + '/auth/me',
            method: 'GET',

            headers: {
                Authorization: 'Bearer ' + token
            },

            success: function (user) {

                localStorage.setItem(
                    'current_user',
                    JSON.stringify(user)
                );

                showDashboard(user);

            },

            error: function () {

                localStorage.removeItem('access_token');
                localStorage.removeItem('current_user');

                showLogin();

            }

        });

    }


    // Handle login.
    $('#loginForm').on('submit', function (event) {

        event.preventDefault();

        const email = $('#email').val().trim();
        const password = $('#password').val();

        const errorBox = $('#errorMessage');
        const loginButton = $('#loginButton');

        errorBox
            .removeClass('alert-success')
            .addClass('alert-danger')
            .addClass('d-none')
            .text('');

        if (!email || !password) {

            errorBox
                .removeClass('d-none')
                .text('Please enter your email and password.');

            return;

        }

        loginButton
            .prop('disabled', true)
            .html(
                '<span class="spinner-border spinner-border-sm me-2"></span>Logging in...'
            );


        $.ajax({

            url: API_URL + '/auth/login',
            method: 'POST',

            data: {
                username: email,
                password: password
            },

            success: function (response) {

                const token = response.access_token;

                if (!token) {

                    errorBox
                        .removeClass('d-none')
                        .text('Login response did not contain an access token.');

                    resetButton();
                    return;

                }

                localStorage.setItem('access_token', token);


                $.ajax({

                    url: API_URL + '/auth/me',
                    method: 'GET',

                    headers: {
                        Authorization: 'Bearer ' + token
                    },

                    success: function (user) {

                        localStorage.setItem(
                            'current_user',
                            JSON.stringify(user)
                        );

                        showDashboard(user);

                        resetButton();

                    },

                    error: function (xhr) {

                        localStorage.removeItem('access_token');
                        localStorage.removeItem('current_user');

                        errorBox
                            .removeClass('d-none')
                            .text('Token verification failed. Please log in again.');

                        resetButton();

                        console.error('Profile request failed:', xhr.responseText);

                    }

                });

            },

            error: function (xhr) {

                let message = 'Login failed. Please check your email and password.';

                if (xhr.responseJSON && xhr.responseJSON.detail) {
                    message = xhr.responseJSON.detail;
                }

                errorBox
                    .removeClass('d-none')
                    .text(message);

                resetButton();

                console.error('Login error:', xhr.responseText);

            }

        });


        function resetButton() {

            loginButton
                .prop('disabled', false)
                .removeClass('btn-success')
                .addClass('btn-primary')
                .html(
                    '<i class="bi bi-box-arrow-in-right me-2"></i>Login'
                );

        }

    });


    // Handle logout.
    $('#logoutButton').on('click', function () {

        localStorage.removeItem('access_token');
        localStorage.removeItem('current_user');

        documentsById = {};

        $('#loginForm')[0].reset();
        $('#documentUploadForm')[0].reset();

        $('#errorMessage')
            .addClass('d-none')
            .text('');

        $('#documentMessage')
            .addClass('d-none')
            .text('');

        showLogin();

    });


// ==========================================
// MEMBER DIRECTORY
// ==========================================

// Load members and designation reference data.
function loadMembers() {

    const token = getToken();

    if (!token) {
        return;
    }

    $('#membersMessage')
        .removeClass('d-none')
        .text('Loading members...');

    $('#membersTable').addClass('d-none');

    $.ajax({

        url: API_URL + '/members/',
        method: 'GET',

        headers: {
            Authorization: 'Bearer ' + token
        },

        success: function (response) {

            members = Array.isArray(response) ? response : [];

            // Load designation names for the directory.
            $.ajax({

                url: API_URL + '/designations/',
                method: 'GET',

                success: function (designations) {

                    designationsById = {};

                    (designations || []).forEach(function (designation) {

                        designationsById[designation.id] = designation.name;

                    });

                    renderMembers();

                },

                error: function (xhr) {

                    console.error(
                        'Could not load designations:',
                        xhr.responseText
                    );

                    designationsById = {};

                    renderMembers();

                }

            });

        },

        error: function (xhr) {

            $('#membersTable').addClass('d-none');

            $('#membersMessage')
                .removeClass('d-none')
                .text(
                    xhr.responseJSON?.detail ||
                    'Could not load members. Please refresh the page.'
                );

            console.error('Member loading failed:', xhr.responseText);

        }

    });

}


// Return all members matching the directory search.
function getFilteredMembers() {

    const searchTerm = String($('#memberSearch').val() || '')
        .trim()
        .toLowerCase();

    return members.filter(function (member) {

        return [
            member.mid,
            member.code,
            member.name,
            member.email,
            member.doj,
            member.gender,
        ].some(function (value) {

            return String(value || '')
                .toLowerCase()
                .includes(searchTerm);

        });

    });

}


// Display members in the directory.
function renderMembers() {

    const filteredMembers = getFilteredMembers();
    const tableBody = $('#membersTableBody');
    const pagination = $('#membersPagination');
    const pageSize = 10;

    tableBody.empty();
    pagination.empty();

    $('#memberCount').text(
        filteredMembers.length + (filteredMembers.length === 1 ? ' member' : ' members')
    );

    if (filteredMembers.length === 0) {

        $('#membersTable').addClass('d-none');

        $('#membersMessage')
            .removeClass('d-none')
            .text(
                members.length === 0
                    ? 'No members have been registered yet.'
                    : 'No members match your search.'
            );

        return;

    }

    const totalPages = Math.ceil(filteredMembers.length / pageSize);

    currentMemberPage = Math.max(
        1,
        Math.min(currentMemberPage, totalPages)
    );

    const startIndex = (currentMemberPage - 1) * pageSize;
    const pageMembers = filteredMembers.slice(
        startIndex,
        startIndex + pageSize
    );

    pageMembers.forEach(function (member) {

        const statusBadge = member.is_active
            ? '<span class="badge bg-success">Active</span>'
            : '<span class="badge bg-secondary">Inactive</span>';

        const joiningDate = member.doj
            ? escapeHtml(formatDate(member.doj))
            : 'Not available';

        const gender = member.gender
            ? escapeHtml(member.gender)
            : '-';

        const row = `
            <tr>
                <td>${escapeHtml(member.mid)}</td>
                <td><span class="member-code">${escapeHtml(member.code || '-')}</span></td>
                <td class="member-name">${escapeHtml(member.name || '-')}</td>
                <td>${escapeHtml(member.email || '-')}</td>
                <td>${joiningDate}</td>
                <td>${gender}</td>
                <td>${statusBadge}</td>
                <td class="text-nowrap">
                    <button
                        type="button"
                        class="btn btn-outline-primary btn-sm member-action-button view-member-button"
                        data-member-id="${Number(member.mid)}"
                        title="View details"
                        aria-label="View details">
                        <i class="bi bi-eye"></i>
                    </button>
                    ${currentProfile && currentProfile.is_admin === true ? `
                    <button
                        type="button"
                        class="btn btn-outline-warning btn-sm member-action-button edit-member-button"
                        data-member-id="${Number(member.mid)}"
                        title="Edit member"
                        aria-label="Edit member">
                        <i class="bi bi-pencil-square"></i>
                    </button>
                    <button
                        type="button"
                        class="btn btn-outline-info btn-sm member-action-button admin-attachments-button"
                        data-member-id="${Number(member.mid)}"
                        title="Manage attachments"
                        aria-label="Manage attachments">
                        <i class="bi bi-paperclip"></i>
                    </button>
                    <button
                        type="button"
                        class="btn btn-outline-danger btn-sm member-action-button delete-member-button"
                        data-member-id="${Number(member.mid)}"
                        title="Delete member"
                        aria-label="Delete member">
                        <i class="bi bi-trash"></i>
                    </button>
                    ` : ''}
                </td>
            </tr>
        `;

        tableBody.append(row);

    });

    $('#membersMessage').addClass('d-none');
    $('#membersTable').removeClass('d-none');

    const firstMember = startIndex + 1;
    const lastMember = Math.min(startIndex + pageSize, filteredMembers.length);

    let paginationButtons = `
        <div class="text-muted small">
            Showing ${firstMember}-${lastMember} of ${filteredMembers.length} members
        </div>
        <nav aria-label="Member directory pages">
            <ul class="pagination pagination-sm mb-0">
                <li class="page-item ${currentMemberPage === 1 ? 'disabled' : ''}">
                    <button class="page-link" type="button"
                        data-member-page="${currentMemberPage - 1}"
                        ${currentMemberPage === 1 ? 'disabled' : ''}>
                        Previous
                    </button>
                </li>
    `;

    for (let page = 1; page <= totalPages; page++) {

        paginationButtons += `
            <li class="page-item ${page === currentMemberPage ? 'active' : ''}">
                <button class="page-link" type="button" data-member-page="${page}">
                    ${page}
                </button>
            </li>
        `;

    }

    paginationButtons += `
                <li class="page-item ${currentMemberPage === totalPages ? 'disabled' : ''}">
                    <button class="page-link" type="button"
                        data-member-page="${currentMemberPage + 1}"
                        ${currentMemberPage === totalPages ? 'disabled' : ''}>
                        Next
                    </button>
                </li>
            </ul>
        </nav>
    `;

    pagination.html(paginationButtons);

}


// Delete a member (administrator only).
$(document).on('click', '.delete-member-button', function () {

    if (!currentProfile || currentProfile.is_admin !== true) {
        return;
    }

    const memberId = Number($(this).attr('data-member-id'));
    const member = members.find(item => Number(item.mid) === memberId);

    if (!member || !Number.isInteger(memberId)) {
        return;
    }

    if (!confirm('Are you sure you want to permanently delete "' +
        (member.name || 'this member') + '"? This action cannot be undone.')) {
        return;
    }

    const token = getToken();
    const deleteButton = $(this);

    if (!token) {
        alert('Your session has expired. Please log in again.');
        return;
    }

    deleteButton.prop('disabled', true);

    $.ajax({
        url: API_BASE_URL + '/members/' + memberId,
        method: 'DELETE',
        headers: {
            Authorization: 'Bearer ' + token
        },
        success: function () {
            alert('Member deleted successfully.');
            loadMembers();
        },
        error: function (xhr) {
            const message = xhr.responseJSON?.detail ||
                'Could not delete this member.';
            alert(message);
            deleteButton.prop('disabled', false);
        }
    });
});

// Refresh the member directory.
$('#refreshMembersButton').on('click', function () {

    loadMembers();

});


// Search the member directory as the user types.
$('#memberSearch').on('input', function () {

    currentMemberPage = 1;
    renderMembers();

});


    // Show the selected member's details.
    $(document).on('click', '.view-member-button', function () {

        const memberId = Number($(this).attr('data-member-id'));

        const member = members.find(function (item) {
            return Number(item.mid) === memberId;
        });

        if (!member) {
            alert('Member details could not be found. Please refresh the directory.');
            return;
        }

        $('#detailCode').text(member.code || '-');
        $('#detailName').text(member.name || '-');
        $('#detailEmail').text(member.email || '-');
        $('#detailDesignation').text(
            designationsById[member.ddid] || 'Not available'
        );
        $('#detailGender').text(member.gender || '-');
        $('#detailJoiningDate').text(member.doj ? formatDate(member.doj) : '-');
        $('#detailAddress').text(member.address || '-');
        $('#detailBio').text(member.short_bio || '-');
        $('#detailStatus').text(
            member.is_active ? 'Active' : 'Inactive'
        );

        const modalElement = document.getElementById('memberDetailsModal');
        const modal = bootstrap.Modal.getOrCreateInstance(modalElement);

        modal.show();

    });


// ==========================================
// EDIT MEMBER FUNCTIONALITY
// ==========================================

// Display messages inside the Edit Member modal.
function showEditMemberMessage(message, type) {
    $('#editMemberMessage')
        .removeClass('d-none alert-success alert-danger alert-warning')
        .addClass('alert-' + type)
        .text(message);
}

// Load districts for the selected country.
function loadEditMemberDistricts(countryId, selectedDistrictId) {

    const districtSelect = $('#editMemberDistrict');

    districtSelect.empty()
        .append($('<option>', {
            value: '',
            text: countryId ? 'Loading districts...' : 'Select country first'
        }))
        .prop('disabled', true);

    if (!countryId) {
        return;
    }

    $.ajax({
        url: API_URL + '/districts/?country_id=' + encodeURIComponent(countryId),
        method: 'GET',

        success: function (districts) {

            districtSelect.empty().append(
                $('<option>', {
                    value: '',
                    text: 'Select district'
                })
            );

            (districts || []).forEach(function (item) {
                districtSelect.append(
                    $('<option>', {
                        value: item.id,
                        text: item.name
                    })
                );
            });

            if (selectedDistrictId) {
                districtSelect.val(String(selectedDistrictId));
            }

            districtSelect.prop('disabled', !districts || districts.length === 0);
        },

        error: function (xhr) {
            console.error('Edit district loading failed:', xhr.responseText);

            districtSelect.empty().append(
                $('<option>', {
                    value: '',
                    text: 'Could not load districts'
                })
            );
        }
    });
}

// Load designations and countries, then select the member's existing values.
function loadEditMemberReferences(member) {

    $('#editMemberDesignation').empty().append(
        $('<option>', { value: '', text: 'Loading designations...' })
    );

    $('#editMemberCountry').empty().append(
        $('<option>', { value: '', text: 'Loading countries...' })
    );

    return $.when(
        $.ajax({
            url: API_URL + '/designations/',
            method: 'GET'
        }),
        $.ajax({
            url: API_URL + '/countries/',
            method: 'GET'
        })
    ).done(function (designationResult, countryResult) {

        const designations = designationResult[0] || [];
        const countries = countryResult[0] || [];

        const designationSelect = $('#editMemberDesignation');
        const countrySelect = $('#editMemberCountry');

        designationSelect.empty().append(
            $('<option>', { value: '', text: 'Select designation' })
        );

        designations.forEach(function (item) {
            designationSelect.append(
                $('<option>', {
                    value: item.id,
                    text: item.name
                })
            );
        });

        countrySelect.empty().append(
            $('<option>', { value: '', text: 'Select country' })
        );

        countries.forEach(function (item) {
            countrySelect.append(
                $('<option>', {
                    value: item.id,
                    text: item.name
                })
            );
        });

        designationSelect.val(String(member.ddid));
        countrySelect.val(String(member.cid));

        loadEditMemberDistricts(member.cid, member.did);

    });
}

// Open the Edit Member modal for the selected member.
$(document).on('click', '.edit-member-button', function () {

    if (!currentProfile || currentProfile.is_admin !== true) {
        alert('Only administrators can edit members.');
        return;
    }

    const memberId = Number($(this).attr('data-member-id'));

    const member = members.find(function (item) {
        return Number(item.mid) === memberId;
    });

    if (!member) {
        alert('Member could not be found. Please refresh the directory.');
        return;
    }

    $('#editMemberForm')[0].reset();

    $('#editMemberMessage')
        .addClass('d-none')
        .removeClass('alert-success alert-danger alert-warning')
        .text('');

    $('#editMemberId').val(member.mid);
    $('#editMemberName').val(member.name || '');
    $('#editMemberEmail').val(member.email || '');
    $('#editMemberPassword').val('');
    $('#editMemberJoiningDate').val(member.doj || '');
    $('#editMemberGender').val(member.gender || '');
    $('#editMemberAddress').val(member.address || '');
    setMemberBio('#editMemberBio', member.short_bio || '');
    $('#editMemberIsActive')
        .val(member.is_active ? 'true' : 'false')
        .prop('disabled', Number(member.mid) === Number(currentProfile.mid));

    const modalElement = document.getElementById('editMemberModal');
    const modal = bootstrap.Modal.getOrCreateInstance(modalElement);

    modal.show();

    loadEditMemberReferences(member).fail(function (xhr) {
        console.error('Edit form reference loading failed:', xhr.responseText);
        showEditMemberMessage(
            'Could not load designation or country options. Please close and try again.',
            'danger'
        );
    });

});

// Reload districts when the country changes.
$('#editMemberCountry').on('change', function () {
    loadEditMemberDistricts($(this).val(), null);
});

// Submit updated member information.
$('#editMemberForm').on('submit', function (event) {

    event.preventDefault();

    if (!currentProfile || currentProfile.is_admin !== true) {
        showEditMemberMessage('Only administrators can edit members.', 'danger');
        return;
    }

    const token = getToken();

    if (!token) {
        showEditMemberMessage(
            'Your login session has expired. Please log in again.',
            'danger'
        );
        return;
    }

    const memberId = Number($('#editMemberId').val());

    const payload = {
        name: $('#editMemberName').val().trim(),
        email: $('#editMemberEmail').val().trim(),
        ddid: Number($('#editMemberDesignation').val()),
        doj: $('#editMemberJoiningDate').val() || null,
        gender: $('#editMemberGender').val() || null,
        cid: Number($('#editMemberCountry').val()),
        did: Number($('#editMemberDistrict').val()),
        address: $('#editMemberAddress').val().trim() || null,
        short_bio: getMemberBio('#editMemberBio') || null,
        is_active: Number($('#editMemberId').val()) === Number(currentProfile.mid)
            ? true
            : $('#editMemberIsActive').val() === 'true'
    };

    const newPassword = $('#editMemberPassword').val();

    if (newPassword) {
        if (newPassword.length < 8) {
            showEditMemberMessage(
                'The new password must contain at least 8 characters.',
                'danger'
            );
            return;
        }

        payload.password = newPassword;
    }

    if (
        !payload.name ||
        !payload.email ||
        !payload.ddid ||
        !payload.cid ||
        !payload.did
    ) {
        showEditMemberMessage(
            'Please complete all required fields.',
            'danger'
        );
        return;
    }

    const saveButton = $('#saveEditMemberButton');

    saveButton.prop('disabled', true).text('Saving...');

    $.ajax({
        url: API_URL + '/members/' + memberId,
        method: 'PUT',
        contentType: 'application/json',
        data: JSON.stringify(payload),

        headers: {
            Authorization: 'Bearer ' + token
        },

        success: function (updatedMember) {

            const index = members.findIndex(function (item) {
                return Number(item.mid) === memberId;
            });

            if (index !== -1) {
                members[index] = updatedMember;
            }

            renderMembers();

            showEditMemberMessage(
                'Member information updated successfully.',
                'success'
            );

            setTimeout(function () {
                bootstrap.Modal.getOrCreateInstance(document.getElementById('editMemberModal')).hide();
                loadMembers();
            }, 3000);

        },

        error: function (xhr) {

            console.error('Member update failed:', xhr.responseText);

            let message = 'Could not update member. Please try again.';

            if (xhr.responseJSON && xhr.responseJSON.detail) {
                const detail = xhr.responseJSON.detail;

                if (Array.isArray(detail)) {
                    message = detail.map(function (item) {
                        return item.msg || 'Invalid information';
                    }).join('; ');
                } else {
                    message = String(detail);
                }
            }

            showEditMemberMessage(message, 'danger');

        },

        complete: function () {
            saveButton.prop('disabled', false).html(
                '<i class="bi bi-check-circle me-1"></i>Save Changes'
            );
        }
    });

});
    // Check authentication when the page opens.
    checkExistingLogin();









// ==========================================
// ADD MEMBER MODAL
// ==========================================


    const ADD_MEMBER_API_URL = 'http://127.0.0.1:8000/api';

    // Show a message inside the Add Member modal.
    function showAddMemberMessage(message, type) {
        $('#addMemberMessage')
            .removeClass('d-none alert-success alert-danger alert-warning')
            .addClass('alert-' + type)
            .text(message);
    }

    // Load designations and countries.
    function loadAddMemberReferences() {

        const designationSelect = $('#newMemberDesignation');
        const countrySelect = $('#newMemberCountry');

        designationSelect.empty().append(
            $('<option>', { value: '', text: 'Loading designations...' })
        );

        countrySelect.empty().append(
            $('<option>', { value: '', text: 'Loading countries...' })
        );

        $.ajax({
            url: ADD_MEMBER_API_URL + '/designations/',
            method: 'GET',

            success: function (designations) {
                designationSelect.empty().append(
                    $('<option>', { value: '', text: 'Select designation' })
                );

                (designations || []).forEach(function (item) {
                    designationSelect.append(
                        $('<option>', {
                            value: item.id,
                            text: item.name
                        })
                    );
                });

                if (!designations || designations.length === 0) {
                    designationSelect.empty().append(
                        $('<option>', { value: '', text: 'No designations available' })
                    );
                }
            },

            error: function (xhr) {
                console.error('Designation loading failed:', xhr.responseText);

                designationSelect.empty().append(
                    $('<option>', { value: '', text: 'Could not load designations' })
                );
            }
        });

        $.ajax({
            url: ADD_MEMBER_API_URL + '/countries/',
            method: 'GET',

            success: function (countries) {
                countrySelect.empty().append(
                    $('<option>', { value: '', text: 'Select country' })
                );

                (countries || []).forEach(function (item) {
                    countrySelect.append(
                        $('<option>', {
                            value: item.id,
                            text: item.name
                        })
                    );
                });

                if (!countries || countries.length === 0) {
                    countrySelect.empty().append(
                        $('<option>', { value: '', text: 'No countries available' })
                    );
                }
            },

            error: function (xhr) {
                console.error('Country loading failed:', xhr.responseText);

                countrySelect.empty().append(
                    $('<option>', { value: '', text: 'Could not load countries' })
                );
            }
        });

    }

    // Load districts belonging to the selected country.
    function loadAddMemberDistricts(countryId) {

        const districtSelect = $('#newMemberDistrict');

        districtSelect.empty();

        if (!countryId) {
            districtSelect
                .append($('<option>', {
                    value: '',
                    text: 'Select country first'
                }))
                .prop('disabled', true);

            return;
        }

        districtSelect
            .append($('<option>', {
                value: '',
                text: 'Loading districts...'
            }))
            .prop('disabled', true);

        $.ajax({
            url: ADD_MEMBER_API_URL + '/districts/?country_id=' + encodeURIComponent(countryId),
            method: 'GET',

            success: function (districts) {
                districtSelect.empty().append(
                    $('<option>', { value: '', text: 'Select district' })
                );

                (districts || []).forEach(function (item) {
                    districtSelect.append(
                        $('<option>', {
                            value: item.id,
                            text: item.name
                        })
                    );
                });

                if (!districts || districts.length === 0) {
                    districtSelect.empty().append(
                        $('<option>', { value: '', text: 'No districts available' })
                    );
                    districtSelect.prop('disabled', true);
                } else {
                    districtSelect.prop('disabled', false);
                }
            },

            error: function (xhr) {
                console.error('District loading failed:', xhr.responseText);

                districtSelect.empty().append(
                    $('<option>', { value: '', text: 'Could not load districts' })
                );
                districtSelect.prop('disabled', true);
            }
        });
    }

    // Open the modal and load its reference data.
    $('#addMemberButton').on('click', function () {

        const modalElement = document.getElementById('addMemberModal');

        if (!modalElement) {
            console.error('Add Member modal was not found.');
            return;
        }

        // Preserve a created member and its pending uploads if a retry is needed.
        if (pendingCreatedMemberId) {
            showAddMemberMessage(
                'Member ' + pendingCreatedMemberCode +
                ' has already been created. Please retry the outstanding uploads.',
                'warning'
            );
        } else {
            resetNewMemberForm();

            $('#addMemberMessage')
                .addClass('d-none')
                .removeClass('alert-success alert-danger alert-warning')
                .text('');

            $('#newMemberDistrict')
                .empty()
                .append($('<option>', {
                    value: '',
                    text: 'Select country first'
                }))
                .prop('disabled', true);
        }

        loadAddMemberReferences();

        bootstrap.Modal.getOrCreateInstance(modalElement).show();
    });

    // When the country changes, load its districts.
    $('#newMemberCountry').on('change', function () {
        loadAddMemberDistricts($(this).val());
    });

    // Track a created member and upload progress to prevent duplicate creation.
    let pendingCreatedMemberId = null;
    let pendingCreatedMemberCode = null;
    let pendingPictureUploaded = false;
    let pendingDocumentsUploaded = false;

    function getUploadError(xhr, fallback) {
        if (xhr && xhr.responseJSON && xhr.responseJSON.detail) {
            const detail = xhr.responseJSON.detail;

            if (Array.isArray(detail)) {
                return detail.map(function (item) {
                    return item.msg || JSON.stringify(item);
                }).join('; ');
            }

            return detail;
        }

        return fallback;
    }

    function resetNewMemberForm() {
        const form = $('#addMemberForm')[0];
        if (form) form.reset();

        $('#newMemberIsActive').prop('checked', true);
        $('#newMemberDesignation').val('').trigger('change');
        $('#newMemberCountry').val('').trigger('change');

        $('#newMemberDistrict')
            .empty()
            .append($('<option>', {
                value: '',
                text: 'Select country first'
            }))
            .prop('disabled', true);

        $('#newMemberJoiningDate').val('');
        if ($('#newMemberJoiningDate').data('flatpickr')) {
            $('#newMemberJoiningDate')[0]._flatpickr.clear();
        }

        if ($('#newMemberBio').next('.note-editor').length) {
            $('#newMemberBio').summernote('code', '');
        } else {
            $('#newMemberBio').val('');
        }

        $('#newMemberProfilePicture').val('');
        $('#newMemberPicturePreview').attr('src', '');
        $('#newMemberPicturePreviewContainer').addClass('d-none');

        $('#newMemberDocumentsContainer .member-document-row').not(':first').remove();
        const firstRow = $('#newMemberDocumentsContainer .member-document-row').first();
        firstRow.find('.member-document-type').val('National ID');
        firstRow.find('.member-document-file').val('');
        firstRow.find('.remove-member-document').prop('disabled', true);

        pendingCreatedMemberId = null;
        pendingCreatedMemberCode = null;
        pendingPictureUploaded = false;
        pendingDocumentsUploaded = false;

        $('#saveNewMemberButton')
            .html('<i class="bi bi-person-plus me-1"></i>Create Member');
    }

    // Preview the selected profile picture.
    $('#newMemberProfilePicture').on('change', function () {
        const file = this.files && this.files[0];

        if (!file) {
            $('#newMemberPicturePreview').attr('src', '');
            $('#newMemberPicturePreviewContainer').addClass('d-none');
            return;
        }

        const allowedTypes = ['image/jpeg', 'image/png', 'image/webp'];

        if (!allowedTypes.includes(file.type)) {
            showAddMemberMessage('Profile picture must be JPEG, PNG or WebP.', 'danger');
            $(this).val('');
            $('#newMemberPicturePreviewContainer').addClass('d-none');
            return;
        }

        if (file.size > 5 * 1024 * 1024) {
            showAddMemberMessage('Profile picture must not exceed 5 MB.', 'danger');
            $(this).val('');
            $('#newMemberPicturePreviewContainer').addClass('d-none');
            return;
        }

        const reader = new FileReader();

        reader.onload = function (event) {
            $('#newMemberPicturePreview')
                .attr('src', event.target.result);

            $('#newMemberPicturePreviewContainer').removeClass('d-none');
        };

        reader.onerror = function () {
            showAddMemberMessage('Could not preview the selected profile picture.', 'danger');
        };

        reader.readAsDataURL(file);
    });

    // Add another document input row.
    $('#addMemberDocumentRow').on('click', function () {
        const rowCount = $('#newMemberDocumentsContainer .member-document-row').length;

        if (rowCount >= 10) {
            showAddMemberMessage('You can select at most 10 documents.', 'warning');
            return;
        }

        const row = $(`
            <div class="row g-2 align-items-end member-document-row mb-2">
                <div class="col-md-4">
                    <label class="form-label">Document Type</label>
                    <select class="form-select member-document-type">
                        <option value="National ID">National ID</option>
                        <option value="Passport">Passport</option>
                        <option value="Certificate">Certificate</option>
                        <option value="Membership Document">Membership Document</option>
                        <option value="Other">Other</option>
                    </select>
                </div>
                <div class="col-md-7">
                    <label class="form-label">Choose File</label>
                    <input type="file" class="form-control member-document-file"
                        accept=".pdf,.jpg,.jpeg,.png,.doc,.docx">
                </div>
                <div class="col-md-1">
                    <button type="button" class="btn btn-outline-danger btn-sm remove-member-document"
                        aria-label="Remove document row">
                        <i class="bi bi-trash"></i>
                    </button>
                </div>
            </div>
        `);

        $('#newMemberDocumentsContainer').append(row);
    });

    // Remove a document input row.
    $('#newMemberDocumentsContainer').on('click', '.remove-member-document', function () {
        $(this).closest('.member-document-row').remove();
    });

    // Create the member first, then upload optional files to that member.
    $('#addMemberForm').on('submit', async function (event) {
        event.preventDefault();

        const token = localStorage.getItem('access_token');

        if (!token) {
            showAddMemberMessage('Your login session has expired. Please log in again.', 'danger');
            return;
        }

        const pictureInput = document.getElementById('newMemberProfilePicture');
        const pictureFile = pictureInput.files && pictureInput.files[0];

        const documentRows = $('#newMemberDocumentsContainer .member-document-row').toArray();
        const selectedDocuments = [];

        for (const row of documentRows) {
            const fileInput = $(row).find('.member-document-file')[0];
            const file = fileInput.files && fileInput.files[0];

            if (file) {
                selectedDocuments.push({
                    file: file,
                    documentType: $(row).find('.member-document-type').val()
                });
            }
        }

        if (pictureFile && pictureFile.size > 5 * 1024 * 1024) {
            showAddMemberMessage('Profile picture must not exceed 5 MB.', 'danger');
            return;
        }

        if (selectedDocuments.length > 10) {
            showAddMemberMessage('You can upload at most 10 documents.', 'danger');
            return;
        }

        let totalDocumentSize = 0;

        for (const item of selectedDocuments) {
            if (item.file.size > 10 * 1024 * 1024) {
                showAddMemberMessage(
                    item.file.name + ' exceeds the 10 MB per-file limit.',
                    'danger'
                );
                return;
            }

            totalDocumentSize += item.file.size;
        }

        if (totalDocumentSize > 50 * 1024 * 1024) {
            showAddMemberMessage('The combined document size must not exceed 50 MB.', 'danger');
            return;
        }

        const saveButton = $('#saveNewMemberButton');
        saveButton.prop('disabled', true).text(
            pendingCreatedMemberId ? 'Uploading...' : 'Creating...'
        );

        try {
            // Create the member only once. A retry continues with outstanding uploads.
            if (!pendingCreatedMemberId) {
                const payload = {
                    name: $('#newMemberName').val().trim(),
                    email: $('#newMemberEmail').val().trim(),
                    password: $('#newMemberPassword').val(),
                    ddid: Number($('#newMemberDesignation').val()),
                    doj: $('#newMemberJoiningDate').val() || null,
                    gender: $('#newMemberGender').val() || null,
                    cid: Number($('#newMemberCountry').val()),
                    did: Number($('#newMemberDistrict').val()),
                    address: $('#newMemberAddress').val().trim() || null,
                    short_bio: getMemberBio('#newMemberBio') || null,
                    is_active: $('#newMemberIsActive').is(':checked')
                };

                const response = await $.ajax({
                    url: ADD_MEMBER_API_URL + '/members/',
                    method: 'POST',
                    contentType: 'application/json',
                    data: JSON.stringify(payload),
                    headers: {
                        Authorization: 'Bearer ' + token
                    }
                });

                if (!response || !response.mid) {
                    throw new Error('The member was created, but the server did not return the member ID. Please check the member directory before trying again.');
                }

                pendingCreatedMemberId = response.mid;
                pendingCreatedMemberCode = response.code || 'Created';
                pendingPictureUploaded = !pictureFile;
                pendingDocumentsUploaded = selectedDocuments.length === 0;
            }

            // Upload the profile picture if one was selected.
            if (!pendingPictureUploaded && pictureFile) {
                const pictureData = new FormData();
                pictureData.append('file', pictureFile);

                await $.ajax({
                    url: ADD_MEMBER_API_URL + '/members/' +
                        encodeURIComponent(pendingCreatedMemberId) + '/profile-picture/',
                    method: 'POST',
                    data: pictureData,
                    processData: false,
                    contentType: false,
                    headers: {
                        Authorization: 'Bearer ' + token
                    }
                });

                pendingPictureUploaded = true;
            }

            // Upload all selected documents with matching document_types fields.
            if (!pendingDocumentsUploaded && selectedDocuments.length > 0) {
                const documentData = new FormData();

                selectedDocuments.forEach(function (item) {
                    documentData.append('files', item.file);
                    documentData.append('document_types', item.documentType);
                });

                await $.ajax({
                    url: ADD_MEMBER_API_URL + '/members/' +
                        encodeURIComponent(pendingCreatedMemberId) + '/documents/',
                    method: 'POST',
                    data: documentData,
                    processData: false,
                    contentType: false,
                    headers: {
                        Authorization: 'Bearer ' + token
                    }
                });

                pendingDocumentsUploaded = true;
            }

            showAddMemberMessage(
                'Member created successfully. Member code: ' + pendingCreatedMemberCode,
                'success'
            );

            resetNewMemberForm();

            const modalElement = document.getElementById('addMemberModal');
            bootstrap.Modal.getOrCreateInstance(modalElement).hide();

            loadMembers();

        } catch (error) {
            console.error('Member creation or upload failed:', error);

            const message = error && error.responseJSON
                ? getUploadError(error, 'An upload failed.')
                : (error.message || 'Could not complete the member registration.');

            if (pendingCreatedMemberId) {
                showAddMemberMessage(
                    'Member ' + pendingCreatedMemberCode +
                    ' has already been created. ' + message +
                    ' Your form is preserved. Click the button again to retry the outstanding upload(s).',
                    'warning'
                );

                saveButton.html('<i class="bi bi-arrow-repeat me-1"></i>Retry Outstanding Uploads');
            } else {
                showAddMemberMessage(message, 'danger');
            }

        } finally {
            saveButton.prop('disabled', false);
        }
    });


// Initialize searchable dropdowns and biography editors in member modals.

    $('#addMemberModal, #editMemberModal').on('shown.bs.modal', function () {

        const modal = $(this);

        // Initialize Select2 once for each dropdown.
        if (typeof $.fn.select2 === 'function') {

            modal.find('select').not('#editMemberIsActive').each(function () {

                const select = $(this);

                if (!select.hasClass('select2-hidden-accessible')) {
                    select.select2({
                        theme: 'bootstrap-5',
                        width: '100%',
                        placeholder: 'Select an option',
                        allowClear: !select.prop('multiple'),
                        closeOnSelect: !select.prop('multiple'),
                        dropdownParent: modal
                    });
                }
            });

        } else {
            console.error('Select2 library is not available.');
        }

        // Initialize the biography editor once per modal.
        if (typeof $.fn.summernote === 'function') {

            modal.find('textarea[id$="MemberBio"]').each(function () {

                const field = $(this);

                if (!field.next('.note-editor').length) {
                    field.summernote({
                        height: 170,
                        placeholder: 'Write a short biography...',
                        toolbar: [
                            ['style', ['bold', 'italic', 'underline', 'clear']],
                            ['font', ['strikethrough']],
                            ['para', ['ul', 'ol', 'paragraph']],
                            ['insert', ['link']],
                            ['view', ['codeview']]
                        ]
                    });
                }
            });

        } else {
            console.error('Summernote library is not available.');
        }
    });

// Directory pagination.
$('#membersPagination').on('click', '[data-member-page]', function () {
    currentMemberPage = Number($(this).attr('data-member-page')) || 1;
    renderMembers();
});

// Export all currently filtered members to CSV.
$('#exportMembersButton').on('click', function () {

    const rows = getFilteredMembers();

    if (rows.length === 0) {
        alert('There are no members to export.');
        return;
    }

    const headers = [
        'ID',
        'Code',
        'Name',
        'Email',
        'Joining Date',
        'Gender',
        'Status'
    ];

    function csvCell(value) {

        let text = String(value ?? '');

        if (/^[=+\-@\t\r]/.test(text)) {
            text = "'" + text;
        }

        return '"' + text.replace(/"/g, '""') + '"';

    }

    const csvRows = [headers.map(csvCell).join(',')];

    rows.forEach(function (member) {

        csvRows.push([
            member.mid,
            member.code,
            member.name,
            member.email,
            member.doj,
            member.gender,
            member.is_active ? 'Active' : 'Inactive'
        ].map(csvCell).join(','));

    });

    const blob = new Blob(
        ['\uFEFF' + csvRows.join('\r\n')],
        { type: 'text/csv;charset=utf-8;' }
    );

    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');

    link.href = url;
    link.download = 'committee-members.csv';

    document.body.appendChild(link);
    link.click();
    link.remove();

    URL.revokeObjectURL(url);

});
// Administrator: view and manage documents belonging to a selected member.
const adminDocumentsById = {};
let adminAttachmentsMemberId = null;

function loadAdminAttachments(memberId) {
    const token = getToken();
    const message = $('#adminAttachmentsMessage');
    const table = $('#adminAttachmentsTable');
    const body = $('#adminAttachmentsTableBody');

    if (!token || !currentProfile || currentProfile.is_admin !== true) return;

    message.removeClass('d-none').text('Loading attachments...');
    table.addClass('d-none');
    body.empty();

    $.ajax({
        url: API_URL + '/members/' + memberId + '/documents/',
        method: 'GET',
        headers: { Authorization: 'Bearer ' + token },
        success: function (response) {
            body.empty();
            Object.keys(adminDocumentsById).forEach(key => delete adminDocumentsById[key]);

            const documents = response.documents || [];

            if (!documents.length) {
                message.removeClass('d-none').text('No documents have been uploaded for this member.');
                return;
            }

            documents.forEach(doc => {
                adminDocumentsById[doc.id] = doc;
                const size = Number(doc.file_size || 0);
                const sizeLabel = size >= 1048576
                    ? (size / 1048576).toFixed(2) + ' MB'
                    : (size / 1024).toFixed(1) + ' KB';
                const uploaded = doc.uploaded_at
                    ? new Date(doc.uploaded_at).toLocaleString()
                    : 'Not available';

                body.append(`
                    <tr>
                        <td class="text-break">${escapeHtml(doc.original_name || 'Document')}</td>
                        <td>${escapeHtml(doc.document_type || 'Other')}</td>
                        <td>${escapeHtml(uploaded)}</td>
                        <td class="text-nowrap">${sizeLabel}</td>
                        <td class="text-nowrap">
                            <button type="button"
                                class="btn btn-outline-primary btn-sm admin-download-attachment"
                                data-id="${Number(doc.id)}" title="Download">
                                <i class="bi bi-download"></i>
                            </button>
                            <button type="button"
                                class="btn btn-outline-danger btn-sm admin-delete-attachment"
                                data-id="${Number(doc.id)}" title="Delete">
                                <i class="bi bi-trash"></i>
                            </button>
                        </td>
                    </tr>
                `);
            });

            message.addClass('d-none');
            table.removeClass('d-none');
        },
        error: function (xhr) {
            message.removeClass('d-none').text(
                xhr.responseJSON?.detail || 'Could not load member attachments.'
            );
        }
    });
}

$(document).on('click', '.admin-attachments-button', function () {
    if (!currentProfile || currentProfile.is_admin !== true) return;

    const memberId = Number($(this).data('member-id'));
    const member = members.find(item => Number(item.mid) === memberId);
    if (!member) return;

    adminAttachmentsMemberId = memberId;
    $('#adminAttachmentsMemberName').text(member.name || '');
    bootstrap.Modal.getOrCreateInstance(
        document.getElementById('adminAttachmentsModal')
    ).show();

    loadAdminAttachments(memberId);
});

$('#refreshAdminAttachmentsButton').on('click', function () {
    if (adminAttachmentsMemberId) loadAdminAttachments(adminAttachmentsMemberId);
});

$('#adminAttachmentsTableBody').on('click', '.admin-download-attachment', function () {
    const id = Number($(this).data('id'));
    const doc = adminDocumentsById[id];
    const token = getToken();
    if (!doc || !token || !adminAttachmentsMemberId) return;

    const button = $(this).prop('disabled', true);

    $.ajax({
        url: API_URL + '/members/' + adminAttachmentsMemberId +
            '/documents/' + id + '/download',
        method: 'GET',
        headers: { Authorization: 'Bearer ' + token },
        xhrFields: { responseType: 'blob' },
        success: function (blob) {
            const objectUrl = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = objectUrl;
            link.download = doc.original_name || 'document';
            document.body.appendChild(link);
            link.click();
            link.remove();
            URL.revokeObjectURL(objectUrl);
        },
        error: function () {
            alert('Could not download this document.');
        },
        complete: function () {
            button.prop('disabled', false);
        }
    });
});

$('#adminAttachmentsTableBody').on('click', '.admin-delete-attachment', function () {
    const id = Number($(this).data('id'));
    const doc = adminDocumentsById[id];
    const token = getToken();
    if (!doc || !token || !adminAttachmentsMemberId) return;

    if (!confirm('Delete "' + doc.original_name + '"? This cannot be undone.')) return;

    const button = $(this).prop('disabled', true);

    $.ajax({
        url: API_URL + '/members/' + adminAttachmentsMemberId + '/documents/' + id,
        method: 'DELETE',
        headers: { Authorization: 'Bearer ' + token },
        success: function () {
            loadAdminAttachments(adminAttachmentsMemberId);
        },
        error: function (xhr) {
            alert(xhr.responseJSON?.detail || 'Could not delete this document.');
            button.prop('disabled', false);
        }
    });
});

// Download an administrator report as a PDF.
$('.report-download-button').on('click', function () {

    if (!currentProfile || currentProfile.is_admin !== true) {
        return;
    }

    const reports = {
        'member-summary': {
            endpoint: 'member-summary',
            filename: 'member-summary.pdf'
        },
        'by-designation': {
            endpoint: 'by-designation',
            filename: 'members-by-designation.pdf'
        },
        'by-district': {
            endpoint: 'by-district',
            filename: 'members-by-district.pdf'
        },
        'gender-summary': {
            endpoint: 'gender-summary',
            filename: 'member-gender-summary.pdf'
        },
        'member-details': {
            endpoint: 'member-details',
            filename: 'member-details.pdf'
        }
    };

    const report = reports[$(this).data('report')];
    const token = getToken();

    if (!report || !token) {
        alert('Unable to download the report. Please log in again.');
        return;
    }

    const button = $(this);
    const originalHtml = button.html();

    button.prop('disabled', true).text('Generating PDF...');

    $.ajax({
        url: API_URL + '/reports/' + report.endpoint + '/pdf/',
        method: 'GET',
        headers: {
            Authorization: 'Bearer ' + token
        },
        xhrFields: {
            responseType: 'blob'
        },
        success: function (blob) {
            const objectUrl = URL.createObjectURL(blob);
            const link = document.createElement('a');

            link.href = objectUrl;
            link.download = report.filename;

            document.body.appendChild(link);
            link.click();
            link.remove();

            URL.revokeObjectURL(objectUrl);
        },
        error: function () {
            alert('Could not generate or download this PDF report.');
        },
        complete: function () {
            button.prop('disabled', false).html(originalHtml);
        }
    });

});



});


